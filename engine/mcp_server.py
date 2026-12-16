"""VersaPyx Studio Antigravity MCP Server (stdio JSON-RPC via mcp.server.mcpserver.MCPServer)."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from agents.media_intelligence import scan_workspace_media
from engine.hardware import detect_hardware
from engine.orchestration.orchestrator import run_orchestration
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry
from engine.orchestration.workflow_engine import execute_workflow, run_skill_guarded
from engine.pipeline import run_autonomous_pipeline
from engine.timeline.editor import (
    add_clip,
    apply_natural_edit_command,
    delete_clip,
    get_active_project_id,
    import_video_to_timeline,
    load_timeline_raw,
    redo,
    render_edited_timeline,
    set_active_project_id,
    split_clip,
    trim_clip,
    undo,
    update_clip,
    update_timeline_global,
)
from presets import list_preset_summaries

mcp = MCPServer(
    "versapyx-studio",
    instructions=(
        "Autonomous AI Video Studio & Post-Generation NLE Editor. Generate full videos, "
        "clip YouTube streams into 9:16 Reels/Shorts, import finished videos to the NLE timeline, "
        "trim/split/grade/caption/mix clips, and export validated masters."
    ),
)

STUDIO_API_BASE = "http://127.0.0.1:8420"


def _resolve_pid(project_id: str) -> str:
    pid = (project_id or "").strip() or get_active_project_id()
    if not pid:
        raise ValueError("No active VersaPyx project open. Call generate_full_video or import_video_to_nle first.")
    return pid


def _notify_studio(event_type: str, project_id: str | None = None, summary: str = "", extra: dict[str, Any] | None = None) -> bool:
    """Push live updates to the open VersaPyx Studio UI via FastAPI broadcast endpoint."""
    payload = {
        "source": "antigravity-mcp",
        "type": event_type,
        "project_id": project_id,
        "summary": summary,
        **(extra or {}),
    }
    try:
        req = urllib.request.Request(
            f"{STUDIO_API_BASE}/api/studio/notify",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            return resp.status == 200
    except Exception:
        return False


@mcp.tool()
def studio_status() -> dict[str, Any]:
    """Inspect VersaPyx hardware telemetry, active open NLE project, and clip count."""
    hw = detect_hardware().to_dict()
    pid = get_active_project_id()
    tl_summary = None
    if pid:
        try:
            tl = load_timeline_raw(pid)
            tl_summary = {
                "project_id": pid,
                "duration_sec": tl.get("duration_sec"),
                "aspect_ratio": tl.get("aspect_ratio"),
                "resolution": f"{tl.get('width')}x{tl.get('height')}@{tl.get('fps')}",
                "color_preset": tl.get("color_preset"),
                "clip_count": len(tl.get("clips") or []),
                "caption_count": len(tl.get("captions") or []),
            }
        except Exception:
            pass
    return {"studio": "VersaPyx Studio v2.0.0", "hardware": hw, "active_project": tl_summary}


@mcp.tool()
def list_projects_and_media() -> dict[str, Any]:
    """List workspace media assets (Raw Clips, Raw Images, inputs) and recent NLE projects."""
    from engine.hardware import ROOT_DIR

    assets = [{"asset_id": a.asset_id, "filename": a.filename, "kind": a.kind, "duration_sec": a.duration_sec, "path": a.path} for a in scan_workspace_media()]
    projects = []
    proot = ROOT_DIR / "projects"
    if proot.exists():
        for pf in sorted(proot.glob("*/project.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:20]:
            try:
                projects.append(json.loads(pf.read_text(encoding="utf-8")))
            except Exception:
                pass
    return {"active_project_id": get_active_project_id(), "assets": assets, "projects": projects}


@mcp.tool()
def list_presets_and_skills(query: str = "") -> dict[str, Any]:
    """Search VersaPyx's 50 production presets/style profiles and all registered AI skills."""
    q = query.strip().lower()
    presets = [p for p in list_preset_summaries() if (not q or q in p["id"].lower() or q in p["name"].lower() or q in p.get("category", "").lower())]
    skills_reg = load_skill_registry()
    skills = [
        {"id": s["id"], "category": s.get("category"), "description": s.get("description", "")}
        for s in skills_reg.get("skills", [])
        if not q or q in s["id"].lower() or q in s.get("description", "").lower() or q in s.get("category", "").lower()
    ]
    return {"presets": presets[:30], "skills": skills[:40], "total_skills": skills_reg.get("total_skills", 212)}


@mcp.tool()
def run_skill(skill_id: str, params_json: str = "{}") -> dict[str, Any]:
    """Execute any registered & enabled VersaPyx skill by ID."""
    params = json.loads(params_json) if params_json.strip() else {}
    return run_skill_guarded(skill_id, params)


@mcp.tool()
def run_saved_workflow(workflow_id: str, inputs_json: str = "{}", project_id: str = "") -> dict[str, Any]:
    """Execute a saved sequential or parallel workflow DAG by workflow_id."""
    inputs = json.loads(inputs_json) if inputs_json.strip() else {}
    return execute_workflow(workflow_id, inputs=inputs, project_id=project_id or None)


@mcp.tool()
def run_ai_orchestration(instruction: str, project_id: str = "", approval_id: str = "", execute: bool = False) -> dict[str, Any]:
    """Analyze or run an AI-orchestrated plan with clarification & approval safety gates."""
    return run_orchestration(
        instruction,
        project_id=project_id or None,
        approval_id=approval_id or None,
        execute=execute,
    )


@mcp.tool()
def generate_full_video(
    prompt: str,
    preset_id: str = "auto",
    aspect_ratio: str = "16:9",
    duration_sec: float = 30.0,
    resolution: str = "1080p",
    script_text: str = "",
    language: str = "en",
    use_blender: bool = False,
) -> dict[str, Any]:
    """Generate a complete AI-edited video from a prompt and open it in the live VersaPyx NLE timeline."""
    res = run_autonomous_pipeline(
        prompt=prompt,
        preset_id=preset_id,
        aspect_ratio=aspect_ratio,
        resolution=resolution,
        duration_sec=duration_sec,
        language=language,
        script_text=script_text or None,
        use_remotion=True,
        use_openverse=True,
        use_blender=use_blender,
    )
    set_active_project_id(res["project_id"])
    _notify_studio("project_generated", res["project_id"], f"Generated '{res['project_id']}' ({res['duration_sec']}s)", {"result": res})
    return res


@mcp.tool()
def clip_youtube_shorts(url: str, count: int = 5, min_sec: float = 20.0, max_sec: float = 40.0) -> dict[str, Any]:
    """Extract top viral highlights from a YouTube video/stream into 9:16 vertical Shorts with YuNet facecam & captions."""
    from engine.clipper.youtube_clipper import clip_youtube_livestream

    res = clip_youtube_livestream(url=url, count=count, min_sec=min_sec, max_sec=max_sec)
    _notify_studio("clips_generated", None, f"Extracted {count} YouTube Shorts", {"clips": res})
    return res


@mcp.tool()
def ytdlp_media_tool(
    url: str,
    download: bool = False,
    audio_only: bool = False,
    write_subtitles: bool = True,
    max_height: int = 1080,
) -> dict[str, Any]:
    """Inspect or download video/audio/subtitles from YouTube, Twitch, Bilibili, Kick, or web URLs via yt-dlp."""
    from integrations.py.ytdlp_bridge import download_media, extract_media_info

    if download:
        res = download_media(url, audio_only=audio_only, write_subtitles=write_subtitles, max_height=max_height)
        _notify_studio("media_downloaded", None, f"Downloaded {res.get('title') or url}", {"result": res})
        return res
    return extract_media_info(url)


@mcp.tool()
def autoclip_video_tool(
    source: str,
    platforms: list[str] | None = None,
    template: str = "editorial",
    srt_path: str = "",
    clip_count: int = 2,
    export_kits: bool = True,
) -> dict[str, Any]:
    """Run local-first zero-LLM AutoClip pipeline to cut highlights, covers, and ZIP publish kits."""
    from integrations.py.autoclip_bridge import autoclip_local_produce

    res = autoclip_local_produce(
        source=source,
        platforms=platforms or ["shorts"],
        template=template or None,
        srt_path=srt_path or None,
        clip_count=clip_count,
        export_kits=export_kits,
    )
    _notify_studio("autoclip_rendered", None, f"AutoClip produced {res.get('clip_count', 0)} clips", {"result": res})
    return res


@mcp.tool()
def postiz_social_publish(
    content: str,
    media_paths: list[str] | None = None,
    provider_types: list[str] | None = None,
    integration_ids: list[str] | None = None,
    publish_type: str = "draft",
    scheduled_at: str = "",
    title: str = "",
) -> dict[str, Any]:
    """Publish, schedule, or package a local Postiz CreatePostDto social bundle for rendered videos."""
    from integrations.py.postiz_bridge import publish_or_schedule_post

    res = publish_or_schedule_post(
        content=content,
        media_paths=media_paths,
        provider_types=provider_types or ["youtube", "instagram"],
        integration_ids=integration_ids,
        publish_type=publish_type,
        scheduled_at=scheduled_at or None,
        title=title or None,
    )
    _notify_studio("postiz_published", None, f"Postiz {res.get('mode')} post prepared", {"result": res})
    return res


@mcp.tool()
def import_video_to_nle(video_path: str, auto_split_scenes: bool = True, preset_id: str = "clean-commercial") -> dict[str, Any]:
    """Load any existing full video MP4 onto the editable VersaPyx Studio timeline (with optional scene detection)."""
    tl = import_video_to_timeline(video_path=video_path, auto_split_scenes=auto_split_scenes, preset_id=preset_id)
    _notify_studio("timeline_updated", tl["project_id"], f"Imported {Path(video_path).name} to NLE timeline", {"timeline": tl})
    return tl


@mcp.tool()
def timeline_inspect(project_id: str = "") -> dict[str, Any]:
    """Inspect all clips, transforms, color grades, captions, and audio mix of the active or specified NLE project."""
    pid = _resolve_pid(project_id)
    return load_timeline_raw(pid)


@mcp.tool()
def timeline_split_clip(clip_id: str, at_sec: float, project_id: str = "") -> dict[str, Any]:
    """Razor-split a timeline clip at timestamp `at_sec` (global timeline seconds)."""
    pid = _resolve_pid(project_id)
    tl = split_clip(pid, clip_id, at_sec)
    _notify_studio("timeline_updated", pid, f"Split {clip_id} at {at_sec:.2f}s", {"timeline": tl})
    return tl


@mcp.tool()
def timeline_trim_clip(
    clip_id: str,
    start_sec: float | None = None,
    duration_sec: float | None = None,
    source_in_sec: float | None = None,
    speed: float | None = None,
    track: str | None = None,
    project_id: str = "",
) -> dict[str, Any]:
    """Trim clip timing, move start_sec/track, adjust source_in_sec, or rate-stretch speed."""
    pid = _resolve_pid(project_id)
    tl = trim_clip(pid, clip_id, start_sec=start_sec, duration_sec=duration_sec, source_in_sec=source_in_sec, speed=speed, track=track)
    _notify_studio("timeline_updated", pid, f"Trimmed/moved {clip_id}", {"timeline": tl})
    return tl


@mcp.tool()
def timeline_update_clip(
    clip_id: str,
    camera_motion: str | None = None,
    transition_in: str | None = None,
    title: str | None = None,
    subtitle: str | None = None,
    lower_third_title: str | None = None,
    lower_third_subtitle: str | None = None,
    scale: float | None = None,
    rotation: float | None = None,
    opacity: float | None = None,
    exposure: float | None = None,
    contrast: float | None = None,
    saturation: float | None = None,
    temperature: float | None = None,
    tint: float | None = None,
    color_preset: str | None = None,
    muted: bool | None = None,
    volume: float | None = None,
    project_id: str = "",
) -> dict[str, Any]:
    """Update transform, color grading, titles/lower-thirds, transitions, or audio levels on any clip."""
    pid = _resolve_pid(project_id)
    patch: dict[str, Any] = {}
    if camera_motion is not None:
        patch["camera_motion"] = camera_motion
    if transition_in is not None:
        patch["transition_in"] = transition_in

    overlay: dict[str, Any] = {}
    if title is not None:
        overlay["title"] = title
    if subtitle is not None:
        overlay["subtitle"] = subtitle
    if lower_third_title is not None:
        overlay["lowerThirdTitle"] = lower_third_title
    if lower_third_subtitle is not None:
        overlay["lowerThirdSubtitle"] = lower_third_subtitle
    if scale is not None:
        overlay["scale"] = scale
    if rotation is not None:
        overlay["rotation"] = rotation
    if opacity is not None:
        overlay["opacity"] = opacity
    if overlay:
        patch["motion_overlay"] = overlay

    cg: dict[str, Any] = {}
    for k, v in [("exposure", exposure), ("contrast", contrast), ("saturation", saturation), ("temperature", temperature), ("tint", tint), ("preset", color_preset)]:
        if v is not None:
            cg[k] = v
    if cg:
        patch["color_grade"] = cg

    vfx: dict[str, Any] = {}
    if muted is not None:
        vfx["muted"] = muted
    if volume is not None:
        vfx["volume"] = volume
    if vfx:
        patch["vfx"] = vfx

    tl = update_clip(pid, clip_id, patch)
    _notify_studio("timeline_updated", pid, f"Updated effects/color on {clip_id}", {"timeline": tl})
    return tl


@mcp.tool()
def timeline_add_clip(
    asset_path: str = "",
    track: str = "V2",
    start_sec: float | None = None,
    duration_sec: float = 4.0,
    asset_kind: str = "image",
    title: str = "",
    lower_third_title: str = "",
    project_id: str = "",
) -> dict[str, Any]:
    """Insert a video, image, or title overlay clip onto track V1/V2/T1/A1."""
    pid = _resolve_pid(project_id)
    overlay = {"title": title, "lowerThirdTitle": lower_third_title, "scale": 1.0, "opacity": 1.0} if (title or lower_third_title) else None
    tl = add_clip(pid, asset_path=asset_path or None, track=track, start_sec=start_sec, duration_sec=duration_sec, asset_kind=asset_kind, overlay=overlay)
    _notify_studio("timeline_updated", pid, f"Added clip on {track}", {"timeline": tl})
    return tl


@mcp.tool()
def timeline_delete_clip(clip_id: str, ripple: bool = False, project_id: str = "") -> dict[str, Any]:
    """Delete a clip from the timeline (optionally ripple-closing the gap)."""
    pid = _resolve_pid(project_id)
    tl = delete_clip(pid, clip_id, ripple=ripple)
    _notify_studio("timeline_updated", pid, f"Deleted {clip_id}", {"timeline": tl})
    return tl


@mcp.tool()
def timeline_natural_edit(instruction: str, playhead_sec: float = 0.0, selected_clip_id: str = "", project_id: str = "") -> dict[str, Any]:
    """Apply a natural-language edit instruction directly onto the active VersaPyx NLE timeline."""
    pid = _resolve_pid(project_id)
    res = apply_natural_edit_command(pid, instruction=instruction, playhead_sec=playhead_sec, selected_clip_id=selected_clip_id or None)
    _notify_studio("timeline_updated", pid, res.get("summary", instruction), {"timeline": res.get("timeline")})
    return res


@mcp.tool()
def timeline_undo_redo(action: str = "undo", project_id: str = "") -> dict[str, Any]:
    """Undo or redo the last edit on the active timeline."""
    pid = _resolve_pid(project_id)
    tl = redo(pid) if action.lower() == "redo" else undo(pid)
    _notify_studio("timeline_updated", pid, f"Timeline {action}", {"timeline": tl})
    return tl


@mcp.tool()
def render_edited_video(project_id: str = "", export_format: str = "mp4-h264", resolution: str = "", fps: int = 0) -> dict[str, Any]:
    """Export the post-generation user/Antigravity edited timeline to MP4/WebM/GIF + 6-pass QA + .fcproj."""
    pid = _resolve_pid(project_id)
    res = render_edited_timeline(
        project_id=pid,
        export_format=export_format,
        resolution=resolution or None,
        fps=fps or None,
    )
    _notify_studio("export_completed", pid, f"Exported {Path(res['output_path']).name}", {"result": res})
    return res


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
