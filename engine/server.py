"""FilmCraft 2.0 Studio Backend API Server (FastAPI + WebSocket render queue + 2.0 endpoints)."""
from __future__ import annotations

import asyncio
import json
import shutil
import threading
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agents.color_grading import COLOR_PRESET_SPECS
from agents.creative_director import create_creative_plan
from agents.media_intelligence import analyze_single_asset, scan_workspace_media
from engine.hardware import ROOT_DIR, detect_hardware, estimate_render_budget
from engine.media_intel import SearchableMediaIndex, classify_raw_footage_groups
from engine.memory import add_user_feedback, load_production_memory, record_project_outcome
from engine.orchestration.modes import repurpose_video
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.pipeline import run_autonomous_pipeline
from engine.quality.review import run_six_pass_review
from engine.voice.engine import VoiceEngine, synthesize_longform_narration
from engine.voice.registry import VOICE_PRESETS
from integrations.py.fcproj_bridge import launch_in_filmcraft_desktop
from integrations.py.openverse_client import OpenverseClient
from presets import load_all_presets, load_style_profiles_30

app = FastAPI(title="VersaPyx Studio Autonomous API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

for mount_name, folder in [
    ("raw-clips", ROOT_DIR / "Raw Clips"),
    ("raw-images", ROOT_DIR / "Raw Images"),
    ("inputs", ROOT_DIR / "inputs"),
    ("previews", ROOT_DIR / "previews"),
    ("outputs", ROOT_DIR / "outputs"),
    ("projects", ROOT_DIR / "projects"),
    ("assets", ROOT_DIR / "assets"),
]:
    folder.mkdir(parents=True, exist_ok=True)
    app.mount(f"/files/{mount_name}", StaticFiles(directory=str(folder)), name=mount_name)

JOBS: dict[str, dict[str, Any]] = {}
JOBS_LOCK = threading.Lock()


class RenderRequest(BaseModel):
    prompt: str
    preset_id: str = "auto"
    aspect_ratio: str = "16:9"
    resolution: str = "1080p"
    fps: int = 30
    duration_sec: float = 30.0
    language: str = "en"
    color_preset: str | None = None
    music_path: str | None = None
    voiceover_path: str | None = None
    script_text: str | None = None
    export_format: str = "mp4-h264"
    use_remotion: bool = True
    use_openverse: bool = True
    use_blender: bool = False
    asset_paths: list[str] | None = None
    project_id: str | None = None


class PlanPreviewRequest(BaseModel):
    prompt: str
    preset_id: str = "auto"
    aspect_ratio: str | None = None
    resolution: str | None = None
    fps: int | None = None
    duration_sec: float | None = None
    color_preset: str | None = None


class VoiceSynthRequest(BaseModel):
    script: str
    preset: str = "documentary-narrator"
    language: str = "en"
    provider: str | None = None


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "version": "2.0.0", "hardware": detect_hardware().to_dict()}


@app.get("/api/presets")
def get_presets() -> dict[str, Any]:
    return {
        "editing_presets": load_all_presets(),
        "style_profiles_30": load_style_profiles_30(),
        "color_presets": [{"id": k, "name": v["name"]} for k, v in COLOR_PRESET_SPECS.items()],
    }


@app.get("/api/skills")
def get_skills() -> dict[str, Any]:
    return load_skill_registry()


@app.post("/api/skills/{skill_id}/run")
def run_skill_endpoint(skill_id: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    return execute_skill(skill_id, params or {})


@app.get("/api/voice/presets")
def get_voice_presets() -> dict[str, Any]:
    eng = VoiceEngine()
    return {"presets": VOICE_PRESETS, "providers": eng.available_providers()}


@app.post("/api/voice/synthesize")
def synth_voice(req: VoiceSynthRequest) -> dict[str, Any]:
    out_dir = ROOT_DIR / "outputs" / f"voice_{uuid.uuid4().hex[:6]}"
    res = synthesize_longform_narration(req.script, out_dir, preset=req.preset, provider=req.provider, language=req.language)
    res["audio_url"] = _to_preview_url(Path(res["master_wav"]))
    return res


@app.get("/api/media")
def list_media() -> dict[str, Any]:
    assets = scan_workspace_media()
    items = []
    for a in assets:
        d = a.model_dump()
        d["preview_url"] = _to_preview_url(Path(a.path))
        items.append(d)
    return {"assets": items, "count": len(items), "grouped": classify_raw_footage_groups(assets)}


@app.get("/api/search")
def search_media(q: str, top_k: int = 5) -> dict[str, Any]:
    assets = scan_workspace_media()
    idx = SearchableMediaIndex()
    idx.build_index(assets)
    return {"query": q, "results": idx.search(q, top_k=top_k)}


@app.post("/api/upload")
async def upload_media(files: list[UploadFile] = File(...), category: str = Form("auto")) -> dict[str, Any]:
    uploaded = []
    for f in files:
        fname = Path(f.filename or f"upload_{uuid.uuid4().hex[:6]}").name
        ext = Path(fname).suffix.lower()
        target_cat = category
        if target_cat == "auto":
            if ext in {".mp4", ".mov", ".mkv", ".avi", ".webm"}:
                target_cat = "videos"
            elif ext in {".mp3", ".wav", ".aac", ".m4a", ".ogg", ".flac"}:
                target_cat = "audio"
            else:
                target_cat = "images"
        if target_cat not in {"images", "videos", "audio", "logos", "references"}:
            target_cat = "images"
        dest_dir = ROOT_DIR / "inputs" / target_cat
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / fname
        with dest_path.open("wb") as out_fh:
            shutil.copyfileobj(f.file, out_fh)
        rep = analyze_single_asset(dest_path, kind_hint="logo" if target_cat == "logos" else None)
        d = rep.model_dump()
        d["preview_url"] = _to_preview_url(dest_path)
        uploaded.append(d)
    return {"uploaded": uploaded}


@app.post("/api/plan")
def preview_plan(req: PlanPreviewRequest) -> dict[str, Any]:
    assets = scan_workspace_media()
    plan = create_creative_plan(
        prompt=req.prompt,
        assets=assets,
        preset_id=req.preset_id,
        aspect_ratio=req.aspect_ratio,
        resolution=req.resolution,
        fps=req.fps,
        duration_sec=req.duration_sec,
        color_preset=req.color_preset,
    )
    selected_skills = select_skills_for_brief(req.prompt, plan.target_duration_sec)
    budget = estimate_render_budget(plan.target_duration_sec, plan.resolution)
    return {"plan": plan.model_dump(), "asset_count": len(assets), "selected_skills": selected_skills, "budget": budget}


@app.get("/api/openverse/audio")
def search_openverse_audio(q: str = "cinematic electronic") -> dict[str, Any]:
    return {"results": OpenverseClient().search_audio(query=q, page_size=8)}


@app.post("/api/repurpose")
def api_repurpose(input_path: str, target_format: str = "reels") -> dict[str, Any]:
    res = repurpose_video(input_path, target_format=target_format)
    res["output_url"] = _to_preview_url(Path(res["output_path"]))
    return res


@app.get("/api/memory")
def get_memory() -> dict[str, Any]:
    return load_production_memory()


@app.post("/api/memory/feedback")
def post_feedback(note: str, approved: bool = True) -> dict[str, Any]:
    return add_user_feedback(note=note, approved=approved)


@app.post("/api/render")
def start_render(req: RenderRequest) -> dict[str, Any]:
    job_id = f"job_{uuid.uuid4().hex[:8]}"
    with JOBS_LOCK:
        JOBS[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "message": "Queued for autonomous production",
            "cancelled": False,
            "request": req.model_dump(),
            "result": None,
            "error": None,
        }

    def worker() -> None:
        def cb(pct: int, msg: str) -> None:
            with JOBS_LOCK:
                if JOBS[job_id]["cancelled"]:
                    raise RuntimeError("Render cancelled by user")
                JOBS[job_id]["status"] = "running"
                JOBS[job_id]["progress"] = pct
                JOBS[job_id]["message"] = msg

        try:
            res = run_autonomous_pipeline(
                prompt=req.prompt,
                preset_id=req.preset_id,
                aspect_ratio=req.aspect_ratio,
                resolution=req.resolution,
                fps=req.fps,
                duration_sec=req.duration_sec,
                language=req.language,
                color_preset=req.color_preset,
                music_path=req.music_path,
                voiceover_path=req.voiceover_path,
                script_text=req.script_text,
                export_format=req.export_format,
                use_remotion=req.use_remotion,
                use_openverse=req.use_openverse,
                use_blender=req.use_blender,
                asset_paths=req.asset_paths,
                project_id=req.project_id,
                progress_cb=cb,
            )
            record_project_outcome(
                project_id=res["project_id"],
                preset_id=res["preset_id"],
                duration_sec=res["duration_sec"],
                qa_passed=bool(res.get("qa", {}).get("passed", True)),
                warnings=res.get("qa", {}).get("warnings", []),
            )
            res["output_url"] = _to_preview_url(Path(res["output_path"]))
            with JOBS_LOCK:
                JOBS[job_id]["status"] = "completed"
                JOBS[job_id]["progress"] = 100
                JOBS[job_id]["message"] = "Export ready"
                JOBS[job_id]["result"] = res
        except Exception as exc:
            with JOBS_LOCK:
                if JOBS[job_id]["cancelled"]:
                    JOBS[job_id]["status"] = "cancelled"
                    JOBS[job_id]["message"] = "Cancelled"
                else:
                    JOBS[job_id]["status"] = "failed"
                    JOBS[job_id]["error"] = str(exc)
                    JOBS[job_id]["message"] = f"Error: {exc}"

    threading.Thread(target=worker, daemon=True).start()
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str) -> dict[str, Any]:
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return dict(job)


@app.post("/api/jobs/{job_id}/cancel")
def cancel_job(job_id: str) -> dict[str, Any]:
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        job["cancelled"] = True
        return {"job_id": job_id, "cancelled": True}


@app.post("/api/jobs/{job_id}/retry")
def retry_job(job_id: str) -> dict[str, Any]:
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        req_data = job["request"]
    return start_render(RenderRequest(**req_data))


@app.get("/api/projects")
def list_projects() -> dict[str, Any]:
    proj_root = ROOT_DIR / "projects"
    items = []
    if proj_root.exists():
        for pf in sorted(proj_root.glob("*/project.json"), reverse=True):
            try:
                data = json.loads(pf.read_text(encoding="utf-8"))
                if data.get("output_path"):
                    data["output_url"] = _to_preview_url(Path(data["output_path"]))
                items.append(data)
            except Exception:
                pass
    return {"projects": items}


@app.get("/api/projects/{project_id}/timeline")
def get_project_timeline(project_id: str) -> dict[str, Any]:
    tl_path = ROOT_DIR / "projects" / project_id / "timeline.json"
    if not tl_path.exists():
        raise HTTPException(status_code=404, detail="Timeline not found")
    return json.loads(tl_path.read_text(encoding="utf-8"))


@app.get("/api/projects/{project_id}/review")
def get_project_review(project_id: str) -> dict[str, Any]:
    proj_dir = ROOT_DIR / "projects" / project_id
    rev_path = proj_dir / "six_pass_review.json"
    if rev_path.exists():
        return json.loads(rev_path.read_text(encoding="utf-8"))
    pjson = json.loads((proj_dir / "project.json").read_text(encoding="utf-8"))
    from engine.models import TimelineSpec
    tl = TimelineSpec(**json.loads((proj_dir / "timeline.json").read_text(encoding="utf-8")))
    return run_six_pass_review(pjson["output_path"], tl, proj_dir / "qa_frames", captions=tl.captions, audio_license=pjson.get("audio_license"))


@app.post("/api/projects/{project_id}/open-desktop")
def open_desktop(project_id: str) -> dict[str, Any]:
    return launch_in_filmcraft_desktop(ROOT_DIR / "projects" / project_id / f"{project_id}.fcproj")


@app.get("/api/download")
def download_output(path: str) -> FileResponse:
    p = Path(path).resolve()
    if not p.exists() or not str(p).startswith(str(ROOT_DIR.resolve())):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(str(p), filename=p.name)


@app.websocket("/ws/jobs/{job_id}")
async def ws_job(websocket: WebSocket, job_id: str) -> None:
    await websocket.accept()
    try:
        while True:
            with JOBS_LOCK:
                job = JOBS.get(job_id)
            if job:
                await websocket.send_json(job)
                if job["status"] in {"completed", "failed", "cancelled"}:
                    break
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        pass


def _to_preview_url(p: Path) -> str | None:
    try:
        rel = p.resolve().relative_to(ROOT_DIR.resolve()).as_posix()
    except Exception:
        return None
    mapping = {
        "Raw Clips/": "/files/raw-clips/",
        "Raw Images/": "/files/raw-images/",
        "inputs/": "/files/inputs/",
        "previews/": "/files/previews/",
        "outputs/": "/files/outputs/",
        "projects/": "/files/projects/",
        "assets/": "/files/assets/",
    }
    for prefix, route in mapping.items():
        if rel.startswith(prefix):
            return route + rel[len(prefix):]
    return None
