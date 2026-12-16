"""FilmCraft End-to-End Autonomous Video Production Pipeline (Phase 4 & 10)."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from agents.caption_engine import export_subtitles, generate_captions
from agents.cinematic_vfx import apply_cinematic_vfx
from agents.color_grading import apply_color_grading
from agents.creative_director import create_creative_plan
from agents.media_intelligence import analyze_single_asset, scan_workspace_media
from agents.motion_graphics import enrich_motion_graphics
from agents.quality_assurance import inspect_and_repair
from agents.rendering_engine import render_project
from agents.sound_designer import mix_master_audio, select_or_prepare_music
from agents.video_editor import build_timeline
from engine.hardware import HardwareProfile, ROOT_DIR, detect_hardware
from engine.media_intel import SearchableMediaIndex
from engine.memory import record_project_outcome
from engine.models import MediaAssetReport, TimelineSpec
from engine.quality.review import run_six_pass_review
from integrations.py.fcproj_bridge import export_fcproj_via_cli
from integrations.py.ffmpeg_engine import aspect_resolution, generate_proxy
from integrations.py.unslop_bridge import audit_promo_timeline, is_product_site_promo


def run_autonomous_pipeline(
    prompt: str,
    preset_id: str | None = "auto",
    aspect_ratio: str | None = None,
    resolution: str | None = None,
    fps: int | None = None,
    duration_sec: float | None = None,
    language: str = "en",
    color_preset: str | None = None,
    music_path: str | None = None,
    voiceover_path: str | None = None,
    script_text: str | None = None,
    export_format: str = "mp4-h264",
    use_remotion: bool = True,
    use_openverse: bool = True,
    use_blender: bool = False,
    use_manim: bool = True,
    generate_fcproj: bool = True,
    asset_paths: list[str] | None = None,
    project_id: str | None = None,
    progress_cb: Callable[[int, str], None] | None = None,
) -> dict[str, Any]:
    """Execute the complete non-destructive FilmCraft pipeline from raw media & prompt to validated MP4."""
    def emit(pct: int, msg: str) -> None:
        if progress_cb:
            progress_cb(pct, msg)

    pid = project_id or f"fc_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:5]}"
    proj_dir = ROOT_DIR / "projects" / pid
    proj_dir.mkdir(parents=True, exist_ok=True)

    emit(5, "Detecting hardware profile and encoder capabilities")
    hw: HardwareProfile = detect_hardware()

    emit(10, "Running Media Intelligence Agent on raw assets")
    if asset_paths:
        assets: list[MediaAssetReport] = [analyze_single_asset(Path(p)) for p in asset_paths if Path(p).exists()]
    else:
        assets = scan_workspace_media()

    # Generate non-destructive proxies for video assets
    proxy_dir = ROOT_DIR / "previews" / "proxies"
    for a in assets:
        if a.kind == "video" and a.usable:
            try:
                generate_proxy(a.path, proxy_dir / f"{a.asset_id}_proxy.mp4")
            except Exception:
                pass

    (proj_dir / "media_report.json").write_text(
        json.dumps([a.model_dump() for a in assets], indent=2),
        encoding="utf-8",
    )
    SearchableMediaIndex().build_index(assets)

    emit(18, "Creative Director Agent planning narrative & storyboard")
    plan = create_creative_plan(
        prompt=prompt,
        assets=assets,
        preset_id=preset_id,
        aspect_ratio=aspect_ratio,
        resolution=resolution,
        fps=fps,
        duration_sec=duration_sec,
        language=language,
        color_preset=color_preset,
        project_id=pid,
    )
    (proj_dir / "storyboard.json").write_text(plan.model_dump_json(indent=2), encoding="utf-8")

    emit(26, "Sound Designer Agent analyzing music & beats")
    beat_map = select_or_prepare_music(
        preset_id=plan.preset_id,
        target_duration=plan.target_duration_sec,
        work_dir=proj_dir,
        user_music_path=music_path,
        prefer_openverse=use_openverse,
    )
    (proj_dir / "audio_license.json").write_text(beat_map.model_dump_json(indent=2), encoding="utf-8")

    emit(34, "Caption Intelligence Agent generating synchronized subtitles")
    speech_source = voiceover_path
    if not speech_source:
        # Check if any primary video asset has speech audio
        vid_audio = [a for a in assets if a.kind == "video" and a.has_audio and a.silence_ratio < 0.85]
        if vid_audio:
            speech_source = vid_audio[0].path
    captions = generate_captions(
        audio_or_video_path=speech_source,
        hw=hw,
        language=plan.language,
        script_text=script_text,
        target_duration_sec=plan.target_duration_sec,
    )
    sub_files = export_subtitles(captions, proj_dir, stem="captions") if captions else {}

    emit(42, "Intelligent Video Editor assembling beat-synchronized timeline")
    timeline: TimelineSpec = build_timeline(
        plan=plan,
        assets=assets,
        beat_map=beat_map,
        captions=captions,
        music_path=beat_map.audio_path,
        voiceover_path=voiceover_path,
    )

    emit(48, "Motion Graphics, Colorist & Cinematic VFX Agents enriching timeline")
    timeline = enrich_motion_graphics(timeline, proj_dir, allow_manim=use_manim)
    timeline = apply_color_grading(timeline, assets)
    timeline = apply_cinematic_vfx(timeline, hw, proj_dir, enable_blender_3d=use_blender)

    unslop_audit: dict[str, Any] | None = None
    if is_product_site_promo(prompt, plan.preset_id):
        unslop_audit = audit_promo_timeline(timeline.model_dump())
        (proj_dir / "unslop_audit.json").write_text(json.dumps(unslop_audit, indent=2), encoding="utf-8")

    (proj_dir / "timeline.json").write_text(timeline.model_dump_json(indent=2), encoding="utf-8")

    emit(52, "Mixing & normalizing master audio track")
    master_wav = proj_dir / "master_audio.wav"
    mix_master_audio(timeline, master_wav, proj_dir)

    ext_map = {
        "mp4-h264": ".mp4",
        "mp4-h265": ".mp4",
        "hevc": ".mp4",
        "h264": ".mp4",
        "webm": ".webm",
        "gif": ".gif",
        "png-sequence": "_frames",
    }
    ext = ext_map.get(export_format.lower(), ".mp4")
    out_file = ROOT_DIR / "outputs" / f"{pid}_{plan.aspect_ratio.replace(':', 'x')}{ext}"

    render_info = render_project(
        timeline=timeline,
        audio_path=master_wav,
        hw=hw,
        work_dir=proj_dir,
        out_path=out_file,
        export_format=export_format,
        use_remotion=use_remotion,
        progress_cb=emit,
    )

    # Run 6-Pass Quality Assurance (skipped only for PNG sequence folder)
    w, h = aspect_resolution(plan.aspect_ratio, plan.resolution)
    review_dict: dict[str, Any] = {}
    if export_format.lower() in {"png", "png-sequence"}:
        qa_dict = {"passed": True, "output_path": render_info["output_path"], "warnings": []}
    else:
        emit(95, "Quality Assurance Agent running 6-pass review")
        review_dict = run_six_pass_review(
            video_path=render_info["output_path"],
            timeline=timeline,
            qa_dir=proj_dir / "qa_frames",
            captions=captions,
            audio_license=beat_map.model_dump(),
            auto_repair=True,
        )
        qa_dict = review_dict["qa_report"]
        (proj_dir / "qa_report.json").write_text(json.dumps(qa_dict, indent=2), encoding="utf-8")

    fcproj_info: dict[str, Any] = {"created": False}
    if generate_fcproj:
        try:
            fcproj_info = export_fcproj_via_cli(timeline.model_dump(), proj_dir / f"{pid}.fcproj")
        except Exception as exc:
            fcproj_info = {"created": False, "error": str(exc)}

    result = {
        "project_id": pid,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "prompt": prompt,
        "preset_id": plan.preset_id,
        "aspect_ratio": plan.aspect_ratio,
        "resolution": plan.resolution,
        "fps": plan.fps,
        "duration_sec": timeline.duration_sec,
        "output_path": render_info["output_path"],
        "renderer_used": render_info["renderer_used"],
        "encoder": render_info["encoder"],
        "subtitles": sub_files,
        "audio_license": beat_map.model_dump(),
        "fcproj": fcproj_info,
        "qa": qa_dict,
        "unslop_audit": unslop_audit,
        "six_pass_review": review_dict,
        "project_dir": str(proj_dir),
        "hardware": hw.to_dict(),
    }
    (proj_dir / "project.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    try:
        from engine.db import record_output, set_active_project_db, upsert_project
        upsert_project(
            pid,
            name=str(plan.brand_name or pid),
            preset=str(plan.preset_id),
            aspect=str(plan.aspect_ratio),
            fps=int(plan.fps),
            duration_sec=float(timeline.duration_sec),
            timeline_path=str(proj_dir / "timeline.json"),
            meta={"output_path": render_info["output_path"], "prompt": prompt},
        )
        set_active_project_db(pid)
        record_output(
            pid,
            None,
            export_format,
            render_info["output_path"],
            duration_sec=float(timeline.duration_sec),
            resolution=plan.resolution,
            qa_passed=bool(qa_dict.get("passed", True)),
        )
    except Exception:
        pass
    record_project_outcome(
        project_id=pid,
        preset_id=plan.preset_id,
        duration_sec=timeline.duration_sec,
        brand_colors=plan.palette,
        qa_passed=bool(qa_dict.get("passed", True)),
        warnings=qa_dict.get("warnings", []),
    )
    emit(100, "Render & QA complete")
    return result
