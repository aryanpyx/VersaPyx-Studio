"""FilmCraft 2.0 Studio Backend API Server (FastAPI + WebSocket render queue + 2.0 endpoints)."""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import json
import shutil
import threading
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agents.color_grading import COLOR_PRESET_SPECS
from agents.creative_director import create_creative_plan
from agents.media_intelligence import analyze_single_asset, scan_workspace_media
from engine.hardware import ROOT_DIR, detect_hardware, estimate_render_budget
from engine.media_intel import SearchableMediaIndex, classify_raw_footage_groups
from engine.memory import add_user_feedback, load_production_memory, record_project_outcome
from engine.orchestration.modes import repurpose_video, restore_footage_conservative
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.pipeline import run_autonomous_pipeline
from engine.quality.review import run_six_pass_review
from engine.timeline.editor import (
    add_clip as nle_add_clip,
    apply_natural_edit_command,
    delete_clip as nle_delete_clip,
    get_active_project_id,
    import_video_to_timeline,
    load_timeline_raw,
    redo as nle_redo,
    render_edited_timeline,
    save_timeline_raw,
    set_active_project_id,
    split_clip as nle_split_clip,
    trim_clip as nle_trim_clip,
    update_clip as nle_update_clip,
    update_timeline_global,
    undo as nle_undo,
)
from engine.voice.engine import VoiceEngine, synthesize_longform_narration
from engine.voice.registry import VOICE_PRESETS
from integrations.py.fcproj_bridge import launch_in_filmcraft_desktop
from integrations.py.openverse_client import OpenverseClient
from presets import load_all_presets, load_style_profiles_30

STUDIO_CLIENTS: set[WebSocket] = set()
STUDIO_EVENTS: list[dict[str, Any]] = []
EVENT_LOOP: asyncio.AbstractEventLoop | None = None


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    global EVENT_LOOP
    EVENT_LOOP = asyncio.get_running_loop()
    yield


app = FastAPI(title="VersaPyx Studio Autonomous API", version="2.0.0", lifespan=_lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _broadcast_studio_event(payload: dict[str, Any]) -> None:
    STUDIO_EVENTS.append(payload)
    if len(STUDIO_EVENTS) > 50:
        del STUDIO_EVENTS[:-50]
    if EVENT_LOOP is not None and STUDIO_CLIENTS:
        for ws in list(STUDIO_CLIENTS):
            try:
                asyncio.run_coroutine_threadsafe(ws.send_json(payload), EVENT_LOOP)
            except Exception:
                STUDIO_CLIENTS.discard(ws)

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
            set_active_project_id(res["project_id"])
            _broadcast_studio_event({"type": "project_generated", "project_id": res["project_id"], "result": res, "source": "studio"})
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
    return _enrich_timeline_urls(json.loads(tl_path.read_text(encoding="utf-8")))


@app.get("/api/media/file")
def stream_media_file(path: str) -> FileResponse:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT_DIR / path
    p = p.resolve()
    if not p.exists() or not p.is_relative_to(ROOT_DIR.resolve()):
        raise HTTPException(status_code=404, detail="Media file not found")
    return FileResponse(str(p))


@app.get("/api/projects/{project_id}/review")
def get_project_review(project_id: str) -> dict[str, Any]:
    proj_dir = ROOT_DIR / "projects" / project_id
    rev_path = proj_dir / "six_pass_review.json"
    if rev_path.exists():
        return json.loads(rev_path.read_text(encoding="utf-8"))
    if not (proj_dir / "project.json").exists() or not (proj_dir / "timeline.json").exists():
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' master or timeline not rendered yet")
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
    if not p.exists() or not p.is_relative_to(ROOT_DIR.resolve()):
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
    return f"/api/media/file?path={rel}"


def _resolve_preview_field(raw: Any) -> str | None:
    if not raw:
        return None
    raw_str = str(raw).strip()
    if raw_str.startswith(("http://", "https://", "/files/", "/api/")):
        return raw_str
    p = Path(raw_str)
    if not p.is_absolute():
        p = ROOT_DIR / raw_str
    return _to_preview_url(p) or f"/api/media/file?path={p.as_posix()}"


def _enrich_timeline_urls(tl: dict[str, Any]) -> dict[str, Any]:
    out = dict(tl)
    out["assetBaseUrl"] = "/api/media"
    for src_key, url_key in (
        ("music_path", "music_url"),
        ("voiceover_path", "voiceover_url"),
        ("logo_path", "logo_url"),
        ("preparedAudioPath", "prepared_audio_url"),
    ):
        resolved = _resolve_preview_field(out.get(src_key))
        if resolved:
            out[url_key] = resolved
    enriched_clips = []
    for c in list(out.get("clips") or []):
        cc = dict(c)
        raw = cc.get("preparedSegmentPath") or cc.get("asset_path")
        if raw and not cc.get("preview_url"):
            cc["preview_url"] = _resolve_preview_field(raw)
        enriched_clips.append(cc)
    out["clips"] = enriched_clips
    return out


# ── Antigravity MCP Sync + Live Studio Bridge ──────────────────────────────────

class NotifyRequest(BaseModel):
    source: str = "antigravity-mcp"
    type: str = "timeline_updated"
    project_id: str | None = None
    summary: str = ""
    timeline: dict[str, Any] | None = None
    result: dict[str, Any] | None = None
    clips: dict[str, Any] | None = None


class ImportVideoRequest(BaseModel):
    video_path: str
    project_id: str | None = None
    auto_split_scenes: bool = True
    preset_id: str = "clean-commercial"


class SplitClipRequest(BaseModel):
    clip_id: str
    at_sec: float


class TrimClipRequest(BaseModel):
    clip_id: str
    start_sec: float | None = None
    duration_sec: float | None = None
    source_in_sec: float | None = None
    speed: float | None = None
    track: str | None = None


class AddClipRequest(BaseModel):
    asset_path: str | None = None
    track: str = "V1"
    start_sec: float | None = None
    duration_sec: float = 4.0
    asset_kind: str = "image"
    overlay: dict[str, Any] | None = None


class CopilotRequest(BaseModel):
    instruction: str
    playhead_sec: float = 0.0
    selected_clip_id: str | None = None


class EditedRenderRequest(BaseModel):
    export_format: str = "mp4-h264"
    resolution: str | None = None
    fps: int | None = None
    use_remotion: bool = True
    generate_fcproj: bool = True


class YouTubeClipRequest(BaseModel):
    url: str
    count: int = 5
    min_sec: float = 20.0
    max_sec: float = 40.0


class RestoreRequest(BaseModel):
    input_path: str
    upscale_to_1080p: bool = False
    deinterlace: bool = False


@app.get("/api/studio/active")
def get_studio_active() -> dict[str, Any]:
    pid = get_active_project_id()
    tl = None
    proj = None
    if pid:
        try:
            tl = _enrich_timeline_urls(load_timeline_raw(pid))
        except Exception:
            pass
        pjson = ROOT_DIR / "projects" / pid / "project.json"
        if pjson.exists():
            try:
                proj = json.loads(pjson.read_text(encoding="utf-8"))
                if proj.get("output_path"):
                    proj["output_url"] = _to_preview_url(Path(proj["output_path"]))
            except Exception:
                pass
    mcp_cfg_path = ROOT_DIR / ".mcp.json"
    mcp_cfg = json.loads(mcp_cfg_path.read_text(encoding="utf-8")) if mcp_cfg_path.exists() else {}
    try:
        from engine.mcp_server import mcp as mcp_instance

        mcp_tools = [t.name for t in getattr(mcp_instance, "_tool_manager", None).list_tools()] if hasattr(mcp_instance, "_tool_manager") else []
    except Exception:
        mcp_tools = []
    if not mcp_tools:
        mcp_tools = [
            "studio_status",
            "list_projects_and_media",
            "list_presets_and_skills",
            "run_skill",
            "generate_full_video",
            "clip_youtube_shorts",
            "ytdlp_media_tool",
            "autoclip_video_tool",
            "postiz_social_publish",
            "import_video_to_nle",
            "timeline_inspect",
            "timeline_split_clip",
            "timeline_trim_clip",
            "timeline_update_clip",
            "timeline_add_clip",
            "timeline_delete_clip",
            "timeline_natural_edit",
            "timeline_undo_redo",
            "render_edited_video",
        ]
    skill_reg = load_skill_registry()
    return {
        "active_project_id": pid,
        "timeline": tl,
        "project": proj,
        "mcp_config": mcp_cfg,
        "mcp_command": f'"{(ROOT_DIR / ".venv" / "Scripts" / "python.exe").as_posix()}" -m engine.mcp_server',
        "mcp_tools": mcp_tools,
        "mcp_tool_count": len(mcp_tools),
        "total_skills": skill_reg.get("total_skills", 212),
        "recent_events": STUDIO_EVENTS[-12:],
    }


@app.post("/api/studio/notify")
def studio_notify(req: NotifyRequest) -> dict[str, Any]:
    payload = req.model_dump()
    if req.project_id:
        set_active_project_id(req.project_id)
    _broadcast_studio_event(payload)
    return {"ok": True, "clients": len(STUDIO_CLIENTS)}


@app.websocket("/ws/studio")
async def ws_studio(websocket: WebSocket) -> None:
    await websocket.accept()
    STUDIO_CLIENTS.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        STUDIO_CLIENTS.discard(websocket)


# ── Post-Generation & Raw-Video Built-In NLE Endpoints ─────────────────────────

@app.post("/api/timeline/import")
def api_import_video_timeline(req: ImportVideoRequest) -> dict[str, Any]:
    src = Path(req.video_path)
    if not src.is_absolute():
        src = ROOT_DIR / req.video_path
    try:
        tl = _enrich_timeline_urls(
            import_video_to_timeline(
                video_path=src,
                project_id=req.project_id,
                auto_split_scenes=req.auto_split_scenes,
                preset_id=req.preset_id,
            )
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    _broadcast_studio_event({"type": "timeline_updated", "project_id": tl["project_id"], "timeline": tl, "source": "studio"})
    return {"project_id": tl["project_id"], "timeline": tl}


@app.put("/api/timeline/{project_id}")
def api_save_timeline(project_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    tl = _enrich_timeline_urls(save_timeline_raw(project_id, payload, push_undo=True, action_label="manual_save"))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"project_id": project_id, "timeline": tl}


@app.post("/api/timeline/{project_id}/split")
def api_split_clip(project_id: str, req: SplitClipRequest) -> dict[str, Any]:
    tl = _enrich_timeline_urls(nle_split_clip(project_id, req.clip_id, req.at_sec))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.post("/api/timeline/{project_id}/trim")
def api_trim_clip(project_id: str, req: TrimClipRequest) -> dict[str, Any]:
    tl = _enrich_timeline_urls(nle_trim_clip(project_id, req.clip_id, req.start_sec, req.duration_sec, req.source_in_sec, req.speed, req.track))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.post("/api/timeline/{project_id}/clip/add")
def api_add_clip(project_id: str, req: AddClipRequest) -> dict[str, Any]:
    tl = _enrich_timeline_urls(nle_add_clip(project_id, req.asset_path, req.track, req.start_sec, req.duration_sec, req.asset_kind, req.overlay))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.patch("/api/timeline/{project_id}/clip/{clip_id}")
def api_update_clip(project_id: str, clip_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    tl = _enrich_timeline_urls(nle_update_clip(project_id, clip_id, patch))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.patch("/api/timeline/{project_id}/global")
def api_update_timeline_global(project_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    tl = _enrich_timeline_urls(update_timeline_global(project_id, patch))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.delete("/api/timeline/{project_id}/clip/{clip_id}")
def api_delete_clip(project_id: str, clip_id: str, ripple: bool = False) -> dict[str, Any]:
    tl = _enrich_timeline_urls(nle_delete_clip(project_id, clip_id, ripple=ripple))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.post("/api/timeline/{project_id}/undo")
def api_undo_timeline(project_id: str) -> dict[str, Any]:
    tl = _enrich_timeline_urls(nle_undo(project_id))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.post("/api/timeline/{project_id}/redo")
def api_redo_timeline(project_id: str) -> dict[str, Any]:
    tl = _enrich_timeline_urls(nle_redo(project_id))
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": tl, "source": "studio"})
    return {"timeline": tl}


@app.post("/api/timeline/{project_id}/copilot")
def api_copilot_edit(project_id: str, req: CopilotRequest) -> dict[str, Any]:
    res = apply_natural_edit_command(project_id, req.instruction, req.playhead_sec, req.selected_clip_id)
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "timeline": res.get("timeline"), "summary": res.get("summary"), "source": "copilot"})
    return res


@app.post("/api/timeline/{project_id}/render")
def api_render_edited_timeline(project_id: str, req: EditedRenderRequest) -> dict[str, Any]:
    job_id = f"edit_{uuid.uuid4().hex[:8]}"
    with JOBS_LOCK:
        JOBS[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "message": "Queued edited timeline render",
            "cancelled": False,
            "request": req.model_dump(),
            "result": None,
            "error": None,
        }

    def worker() -> None:
        def cb(pct: int, msg: str) -> None:
            with JOBS_LOCK:
                if JOBS[job_id]["cancelled"]:
                    raise RuntimeError("Cancelled")
                JOBS[job_id]["status"] = "running"
                JOBS[job_id]["progress"] = pct
                JOBS[job_id]["message"] = msg

        try:
            res = render_edited_timeline(
                project_id=project_id,
                export_format=req.export_format,
                resolution=req.resolution,
                fps=req.fps,
                use_remotion=req.use_remotion,
                generate_fcproj=req.generate_fcproj,
                progress_cb=cb,
            )
            res["output_url"] = _to_preview_url(Path(res["output_path"]))
            _broadcast_studio_event({"type": "export_completed", "project_id": project_id, "result": res, "source": "studio"})
            with JOBS_LOCK:
                JOBS[job_id]["status"] = "completed"
                JOBS[job_id]["progress"] = 100
                JOBS[job_id]["message"] = "Edited export ready"
                JOBS[job_id]["result"] = res
        except Exception as exc:
            with JOBS_LOCK:
                JOBS[job_id]["status"] = "failed"
                JOBS[job_id]["error"] = str(exc)
                JOBS[job_id]["message"] = f"Error: {exc}"

    threading.Thread(target=worker, daemon=True).start()
    return {"job_id": job_id}


# ── YouTube Shorts Clipper & Video Restoration Endpoints ───────────────────────

@app.get("/api/clipper/shorts")
def api_list_shorts() -> dict[str, Any]:
    manifests = []
    out_root = ROOT_DIR / "outputs"
    if out_root.exists():
        for mf in sorted(out_root.glob("**/shorts_manifest.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                data = json.loads(mf.read_text(encoding="utf-8"))
                for c in data.get("clips", []):
                    if c.get("output_mp4"):
                        c["preview_url"] = _to_preview_url(Path(c["output_mp4"]))
                manifests.append(data)
            except Exception:
                pass
    return {"manifests": manifests}


@app.post("/api/clipper/youtube")
def api_clip_youtube(req: YouTubeClipRequest) -> dict[str, Any]:
    job_id = f"clip_{uuid.uuid4().hex[:8]}"
    with JOBS_LOCK:
        JOBS[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 5,
            "message": "Queued YouTube 9:16 clipping job",
            "cancelled": False,
            "request": req.model_dump(),
            "result": None,
            "error": None,
        }

    def worker() -> None:
        try:
            with JOBS_LOCK:
                JOBS[job_id]["status"] = "running"
                JOBS[job_id]["progress"] = 25
                JOBS[job_id]["message"] = "Analyzing stream highlights & facecam layout..."
            from engine.clipper.youtube_clipper import clip_youtube_livestream

            res = clip_youtube_livestream(url=req.url, count=req.count, min_sec=req.min_sec, max_sec=req.max_sec)
            for c in res.get("clips", []):
                if c.get("output_mp4"):
                    c["preview_url"] = _to_preview_url(Path(c["output_mp4"]))
            _broadcast_studio_event({"type": "clips_generated", "clips": res, "source": "studio"})
            with JOBS_LOCK:
                JOBS[job_id]["status"] = "completed"
                JOBS[job_id]["progress"] = 100
                JOBS[job_id]["message"] = f"Prepared {len(res.get('clips', []))} Shorts"
                JOBS[job_id]["result"] = res
        except Exception as exc:
            with JOBS_LOCK:
                JOBS[job_id]["status"] = "failed"
                JOBS[job_id]["error"] = str(exc)
                JOBS[job_id]["message"] = f"Error: {exc}"

    threading.Thread(target=worker, daemon=True).start()
    return {"job_id": job_id}


@app.post("/api/restore")
def api_restore_video(req: RestoreRequest) -> dict[str, Any]:
    res = restore_footage_conservative(req.input_path, upscale_to_1080p=req.upscale_to_1080p, deinterlace=req.deinterlace)
    res["output_url"] = _to_preview_url(Path(res["output_path"]))
    return res


@app.post("/api/unslop/audit")
def api_unslop_audit(payload: dict[str, Any]) -> dict[str, Any]:
    return execute_skill("unslop", {"action": "audit", **payload})


@app.post("/api/unslop/snapshot")
def api_unslop_snapshot(payload: dict[str, Any]) -> dict[str, Any]:
    return execute_skill("unslop", {"action": "snapshot", **payload})


@app.post("/api/unslop/story")
def api_unslop_story(payload: dict[str, Any]) -> dict[str, Any]:
    return execute_skill("unslop", {"action": "story", **payload})


@app.get("/framecap")
def serve_framecap_studio() -> FileResponse:
    from integrations.py.framecap_bridge import FRAMECAP_HTML

    if not FRAMECAP_HTML.exists():
        raise HTTPException(status_code=404, detail="Framecap_Caption_Studio.html not installed")
    return FileResponse(str(FRAMECAP_HTML), media_type="text/html")


@app.get("/api/framecap/status")
def api_framecap_status() -> dict[str, Any]:
    from integrations.py.framecap_bridge import probe_framecap

    return probe_framecap()


@app.get("/api/framecap/export-srt/{project_id}")
def api_framecap_export_srt(project_id: str) -> Response:
    from integrations.py.framecap_bridge import export_project_srt_for_framecap

    try:
        res = export_project_srt_for_framecap(project_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(
        content=res["srt_text"],
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{project_id}_captions.srt"'},
    )


@app.post("/api/framecap/import-srt")
def api_framecap_import_srt(payload: dict[str, Any]) -> dict[str, Any]:
    from integrations.py.framecap_bridge import import_framecap_srt_to_project

    project_id = str(payload.get("project_id") or "").strip()
    srt_src = payload.get("srt_text") or payload.get("srt_path") or ""
    if not project_id or not srt_src:
        raise HTTPException(status_code=422, detail="project_id and srt_text or srt_path are required")
    res = import_framecap_srt_to_project(project_id, srt_src)
    _broadcast_studio_event({"type": "timeline_updated", "project_id": project_id, "source": "framecap"})
    return res


# ── yt-dlp, AutoClip, and Postiz Integration Endpoints ───────────────────────

@app.get("/api/ytdlp/status")
def api_ytdlp_status() -> dict[str, Any]:
    from integrations.py.ytdlp_bridge import probe_ytdlp

    return probe_ytdlp()


@app.post("/api/ytdlp/probe-url")
def api_ytdlp_probe_url(payload: dict[str, Any]) -> dict[str, Any]:
    from integrations.py.ytdlp_bridge import extract_media_info

    url = str(payload.get("url") or "").strip()
    if not url:
        raise HTTPException(status_code=422, detail="url is required")
    try:
        return extract_media_info(
            url,
            include_formats=bool(payload.get("include_formats", True)),
            cookies_from_browser=payload.get("cookies_from_browser"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"yt-dlp probe failed: {exc}") from exc


@app.post("/api/ytdlp/download")
def api_ytdlp_download(payload: dict[str, Any]) -> dict[str, Any]:
    from integrations.py.ytdlp_bridge import download_media

    url = str(payload.get("url") or "").strip()
    if not url:
        raise HTTPException(status_code=422, detail="url is required")

    if payload.get("async_job"):
        job_id = f"ytdl_{uuid.uuid4().hex[:8]}"
        with JOBS_LOCK:
            JOBS[job_id] = {
                "job_id": job_id,
                "status": "queued",
                "progress": 5,
                "message": "Queued yt-dlp media download",
                "cancelled": False,
                "request": payload,
                "result": None,
                "error": None,
            }

        def worker() -> None:
            try:
                with JOBS_LOCK:
                    JOBS[job_id]["status"] = "running"
                    JOBS[job_id]["progress"] = 25
                    JOBS[job_id]["message"] = "Downloading media & subtitles via yt-dlp..."
                res = download_media(
                    url,
                    output_dir=payload.get("output_dir"),
                    format_spec=payload.get("format_spec"),
                    audio_only=bool(payload.get("audio_only", False)),
                    write_subtitles=bool(payload.get("write_subtitles", True)),
                    subtitle_langs=payload.get("subtitle_langs"),
                    cookies_from_browser=payload.get("cookies_from_browser"),
                    max_height=int(payload.get("max_height", 1080)),
                )
                if res.get("output_path"):
                    res["preview_url"] = _to_preview_url(Path(res["output_path"]))
                _broadcast_studio_event({"type": "media_downloaded", "result": res, "source": "yt-dlp"})
                with JOBS_LOCK:
                    JOBS[job_id]["status"] = "completed"
                    JOBS[job_id]["progress"] = 100
                    JOBS[job_id]["message"] = f"Downloaded {Path(res['output_path']).name}"
                    JOBS[job_id]["result"] = res
            except Exception as exc:
                with JOBS_LOCK:
                    JOBS[job_id]["status"] = "failed"
                    JOBS[job_id]["error"] = str(exc)
                    JOBS[job_id]["message"] = f"Error: {exc}"

        threading.Thread(target=worker, daemon=True).start()
        return {"job_id": job_id}

    try:
        res = download_media(
            url,
            output_dir=payload.get("output_dir"),
            format_spec=payload.get("format_spec"),
            audio_only=bool(payload.get("audio_only", False)),
            write_subtitles=bool(payload.get("write_subtitles", True)),
            subtitle_langs=payload.get("subtitle_langs"),
            cookies_from_browser=payload.get("cookies_from_browser"),
            max_height=int(payload.get("max_height", 1080)),
        )
        if res.get("output_path"):
            res["preview_url"] = _to_preview_url(Path(res["output_path"]))
        return res
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"yt-dlp download failed: {exc}") from exc


@app.get("/api/autoclip/status")
def api_autoclip_status() -> dict[str, Any]:
    from integrations.py.autoclip_bridge import list_autoclip_catalog, probe_autoclip

    return {**probe_autoclip(), **list_autoclip_catalog()}


@app.post("/api/autoclip/prepare")
def api_autoclip_prepare(payload: dict[str, Any]) -> dict[str, Any]:
    from integrations.py.autoclip_bridge import prepare_autoclip_media

    source = str(payload.get("source") or "").strip()
    if not source:
        raise HTTPException(status_code=422, detail="source is required")
    try:
        return prepare_autoclip_media(
            source,
            name=payload.get("name"),
            srt_path=payload.get("srt_path"),
            browser=payload.get("browser"),
            transcribe=bool(payload.get("transcribe", False)),
            extract_keyframes=bool(payload.get("extract_keyframes", False)),
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/autoclip/render")
def api_autoclip_render(payload: dict[str, Any]) -> dict[str, Any]:
    from integrations.py.autoclip_bridge import autoclip_local_produce, render_autoclip_plan

    def _enrich(res: dict[str, Any]) -> dict[str, Any]:
        for item in res.get("outputs", []):
            if item.get("video_path"):
                item["preview_url"] = _to_preview_url(Path(item["video_path"]))
            if item.get("cover_path"):
                item["cover_url"] = _to_preview_url(Path(item["cover_path"]))
        _broadcast_studio_event({"type": "autoclip_rendered", "result": res, "source": "autoclip"})
        return res

    if payload.get("project_id") and payload.get("clips"):
        try:
            res = render_autoclip_plan(
                str(payload["project_id"]),
                list(payload["clips"]),
                platforms=payload.get("platforms"),
                template=payload.get("template"),
                subtitles=bool(payload.get("subtitles", True)),
                brand_outro=bool(payload.get("brand_outro", False)),
                export_kits=bool(payload.get("export_kits", True)),
            )
            return _enrich(res)
        except (ValueError, FileNotFoundError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    source = str(payload.get("source") or "").strip()
    if not source:
        raise HTTPException(status_code=422, detail="source or (project_id + clips) is required")
    try:
        res = autoclip_local_produce(
            source,
            platforms=payload.get("platforms"),
            template=payload.get("template"),
            srt_path=payload.get("srt_path"),
            clips=payload.get("clips"),
            clip_count=int(payload.get("clip_count", 2)),
            subtitles=bool(payload.get("subtitles", True)),
            brand_outro=bool(payload.get("brand_outro", False)),
            export_kits=bool(payload.get("export_kits", True)),
            name=payload.get("name"),
            transcribe=bool(payload.get("transcribe", False)),
        )
        return _enrich(res)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/postiz/status")
def api_postiz_status(check_live: bool = False) -> dict[str, Any]:
    from integrations.py.postiz_bridge import probe_postiz

    return probe_postiz(check_live=check_live)


@app.post("/api/postiz/config")
def api_postiz_config(payload: dict[str, Any]) -> dict[str, Any]:
    from integrations.py.postiz_bridge import save_postiz_config

    return save_postiz_config(payload.get("base_url"), payload.get("api_key"))


@app.get("/api/postiz/integrations")
def api_postiz_integrations(group: str | None = None) -> dict[str, Any]:
    from integrations.py.postiz_bridge import list_postiz_integrations

    try:
        return list_postiz_integrations(group=group)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Postiz integrations fetch failed: {exc}") from exc


@app.get("/api/postiz/posts")
def api_postiz_posts(start_date: str | None = None, end_date: str | None = None) -> dict[str, Any]:
    from integrations.py.postiz_bridge import list_postiz_posts

    return list_postiz_posts(start_date=start_date, end_date=end_date)


@app.post("/api/postiz/publish")
def api_postiz_publish(payload: dict[str, Any]) -> dict[str, Any]:
    from integrations.py.postiz_bridge import publish_or_schedule_post

    content = str(payload.get("content") or "").strip()
    if not content:
        raise HTTPException(status_code=422, detail="content is required")
    try:
        res = publish_or_schedule_post(
            content,
            media_paths=payload.get("media_paths"),
            integration_ids=payload.get("integration_ids"),
            provider_types=payload.get("provider_types"),
            publish_type=str(payload.get("publish_type") or "draft"),
            scheduled_at=payload.get("scheduled_at"),
            short_link=bool(payload.get("short_link", False)),
            title=payload.get("title"),
            tags=payload.get("tags"),
        )
        _broadcast_studio_event({"type": "postiz_published", "result": res, "source": "postiz"})
        return res
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Postiz publish failed: {exc}") from exc


@app.delete("/api/postiz/posts/{post_id}")
def api_postiz_delete(post_id: str) -> dict[str, Any]:
    from integrations.py.postiz_bridge import delete_postiz_post

    try:
        return delete_postiz_post(post_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Postiz delete failed: {exc}") from exc


# ── Live Antigravity Connection Diagnostics & Software Capabilities ──────────

@app.get("/api/antigravity/status")
def api_antigravity_status() -> dict[str, Any]:
    mcp_cfg_path = ROOT_DIR / ".mcp.json"
    mcp_cfg = json.loads(mcp_cfg_path.read_text(encoding="utf-8")) if mcp_cfg_path.exists() else {}
    from engine.mcp_server import mcp as mcp_instance

    tool_names = [t.name for t in getattr(mcp_instance, "_tool_manager", None).list_tools()] if hasattr(mcp_instance, "_tool_manager") else []
    skill_reg = load_skill_registry()
    py_exe = (ROOT_DIR / ".venv" / "Scripts" / "python.exe").as_posix()
    global_cfg = {
        "mcpServers": {
            "versapyx-studio": {
                "command": py_exe,
                "args": ["-m", "engine.mcp_server"],
                "env": {"PYTHONPATH": ROOT_DIR.as_posix()},
            }
        }
    }
    return {
        "connected_clients": len(STUDIO_CLIENTS),
        "mcp_config_path": str(mcp_cfg_path),
        "mcp_config_exists": mcp_cfg_path.is_file(),
        "mcp_config": mcp_cfg,
        "global_mcp_config": global_cfg,
        "mcp_tools": tool_names,
        "mcp_tool_count": len(tool_names),
        "total_skills": skill_reg.get("total_skills", 212),
        "active_project_id": get_active_project_id(),
        "desktop_exe": str(ROOT_DIR / "VersaPyxStudio.exe") if (ROOT_DIR / "VersaPyxStudio.exe").is_file() else None,
        "recent_events": STUDIO_EVENTS[-15:],
    }


@app.post("/api/antigravity/test-mcp")
async def api_antigravity_test_mcp() -> dict[str, Any]:
    import time
    from engine.mcp_server import mcp as mcp_instance, studio_status

    t0 = time.perf_counter()
    tools = await mcp_instance.list_tools()
    status_res = studio_status()
    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    reg = load_skill_registry()
    payload = {
        "ok": len(tools) >= 19,
        "latency_ms": latency_ms,
        "tool_count": len(tools),
        "tools": [t.name for t in tools],
        "skill_count": reg.get("total_skills", 212),
        "active_project": status_res.get("active_project"),
        "hardware": status_res.get("hardware", {}).get("preferred_video_encoder"),
    }
    _broadcast_studio_event(
        {
            "type": "antigravity_self_test",
            "source": "antigravity-mcp",
            "summary": f"Antigravity MCP Verified ({len(tools)} tools, {latency_ms}ms)",
        }
    )
    return payload


@app.get("/api/system/capabilities")
def api_system_capabilities() -> dict[str, Any]:
    hw = detect_hardware().to_dict()
    tool_reg_path = ROOT_DIR / "TOOL_REGISTRY.json"
    tools = json.loads(tool_reg_path.read_text(encoding="utf-8")).get("tools", {}) if tool_reg_path.exists() else {}
    skill_reg = load_skill_registry()
    has_pywebview = False
    try:
        import webview  # noqa: F401
        has_pywebview = True
    except Exception:
        pass
    return {
        "software": {
            "name": "VersaPyx Studio",
            "version": "2.0.0",
            "desktop_exe": str(ROOT_DIR / "VersaPyxStudio.exe") if (ROOT_DIR / "VersaPyxStudio.exe").is_file() else None,
            "installer_exe": str(ROOT_DIR / "outputs" / "installer" / "VersaPyxStudio-LauncherSetup.exe")
            if (ROOT_DIR / "outputs" / "installer" / "VersaPyxStudio-LauncherSetup.exe").is_file()
            else None,
            "pywebview_ready": has_pywebview,
        },
        "hardware": hw,
        "skills_total": skill_reg.get("total_skills", 212),
        "presets_count": len(load_all_presets()),
        "style_profiles_count": len(load_style_profiles_30()),
        "color_presets_count": len(COLOR_PRESET_SPECS),
        "tools": tools,
    }


# Serve built standalone Studio frontend when `dist/` is present
DIST_DIR = ROOT_DIR / "dist"
if DIST_DIR.exists() and (DIST_DIR / "index.html").exists():
    app.mount("/", StaticFiles(directory=str(DIST_DIR), html=True), name="studio-ui")
