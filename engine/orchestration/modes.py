"""Part 10: FilmCraft 2.0 Autonomous Editing Modes.

Implements Mode 1-10 entry points including Reference-Based Style Analysis,
Smart Social Repurposing, Conservative Video Restoration, Voiceover Video Generation,
and Long-Form Documentary Assembly.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

from agents.media_intelligence import analyze_single_asset, scan_workspace_media
from engine.hardware import HardwareProfile, ROOT_DIR, detect_hardware
from engine.pipeline import run_autonomous_pipeline
from engine.timeline.longform import build_longform_hierarchy, parse_duration_string, render_longform_chunked
from engine.voice.engine import synthesize_longform_narration
from integrations.py.ffmpeg_engine import aspect_resolution


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def analyze_reference_video(reference_path: str | Path) -> dict[str, Any]:
    """Mode 3: Extract pacing, aspect ratio, average shot duration, and palette from reference video."""
    p = Path(reference_path)
    if not p.exists():
        raise FileNotFoundError(f"Reference video not found: {p}")
    rep = analyze_single_asset(p, kind_hint="reference")
    cuts = rep.scene_cuts_sec or []
    if len(cuts) >= 2:
        intervals = [cuts[i + 1] - cuts[i] for i in range(len(cuts) - 1)]
        avg_cut = round(sum(intervals) / len(intervals), 2)
    else:
        avg_cut = round(max(1.2, rep.duration_sec / 6.0), 2)

    recommended_preset = "high-energy-tech-aftermovie" if avg_cut < 1.8 else "cinematic-documentary"
    return {
        "reference_path": str(p.resolve()),
        "duration_sec": rep.duration_sec,
        "orientation": rep.orientation,
        "detected_cuts": len(cuts),
        "estimated_avg_shot_sec": avg_cut,
        "exposure_profile": rep.exposure_status,
        "recommended_preset": recommended_preset,
        "note": "Extracted editorial pacing and structure without copying protected footage.",
    }


def repurpose_video(
    input_video: str | Path,
    target_format: str = "reels",
    out_dir: Path | None = None,
    hw: HardwareProfile | None = None,
) -> dict[str, Any]:
    """Mode 7: Smart Repurposing from long-form/landscape into 9:16 Reels/Shorts, 1:1 Square, or teaser."""
    hw = hw or detect_hardware()
    src = Path(input_video)
    if not src.exists():
        raise FileNotFoundError(f"Input video not found: {src}")

    fmt_map = {
        "reels": ("9:16", 25.0),
        "shorts": ("9:16", 30.0),
        "square": ("1:1", 20.0),
        "trailer": ("16:9", 30.0),
        "teaser": ("16:9", 15.0),
    }
    aspect, target_dur = fmt_map.get(target_format.lower(), ("9:16", 25.0))
    rep = analyze_single_asset(src)
    w, h = aspect_resolution(aspect, "1080p")
    cx, cy = rep.subject_center

    clip_dur = min(target_dur, max(3.0, rep.duration_sec if rep.duration_sec > 0 else target_dur))
    start_sec = rep.key_moments_sec[0] if rep.key_moments_sec else 0.0
    if rep.duration_sec > clip_dur:
        start_sec = min(start_sec, rep.duration_sec - clip_dur)
    else:
        start_sec = 0.0

    dest_dir = out_dir or (ROOT_DIR / "outputs" / "repurposed")
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = dest_dir / f"{src.stem}_{target_format}_{aspect.replace(':', 'x')}.mp4"

    vf = (
        f"scale='max({w},iw*{h}/ih)':'max({h},ih*{w}/iw)':force_original_aspect_ratio=increase,"
        f"crop={w}:{h}:(iw-{w})*{cx:.3f}:(ih-{h})*{cy:.3f},setsar=1,fps=30,format=yuv420p"
    )
    v_enc = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19"] if hw.preferred_video_encoder == "h264_nvenc" else ["-c:v", "libx264", "-preset", "fast", "-crf", "19"]
    cmd = [
        _ffmpeg(), "-y",
        "-ss", f"{start_sec:.3f}", "-t", f"{clip_dur:.3f}",
        "-i", str(src),
        "-vf", vf,
        *v_enc, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if res.returncode != 0 and "h264_nvenc" in cmd:
        cmd_cpu = [x if x != "h264_nvenc" else "libx264" for x in cmd]
        subprocess.run(cmd_cpu, check=True, capture_output=True, text=True, timeout=180)
    elif res.returncode != 0:
        raise RuntimeError(f"Repurpose failed: {res.stderr[-400:]}")

    return {
        "mode": "smart-repurposing",
        "source": str(src),
        "format": target_format,
        "aspect_ratio": aspect,
        "width": w,
        "height": h,
        "duration_sec": round(clip_dur, 2),
        "reframe_center": [cx, cy],
        "output_path": str(out_mp4.resolve()),
    }


def restore_footage_conservative(
    input_video: str | Path,
    out_path: Path | None = None,
    upscale_to_1080p: bool = False,
    deinterlace: bool = False,
) -> dict[str, Any]:
    """Mode 8: Conservative restoration (denoise, deflicker, subtle deblock/sharpen, optional deinterlace)."""
    src = Path(input_video)
    if not src.exists():
        raise FileNotFoundError(f"Input not found: {src}")
    dest = out_path or (ROOT_DIR / "outputs" / f"{src.stem}_restored.mp4")
    dest.parent.mkdir(parents=True, exist_ok=True)

    filters = ["hqdn3d=1.5:1.5:4:4", "deflicker=mode=am:size=5", "unsharp=5:5:0.45:5:5:0.0"]
    if deinterlace:
        filters.insert(0, "yadif=mode=0")
    if upscale_to_1080p:
        filters.append("scale=-2:1080:flags=lanczos")
    filters.append("format=yuv420p")

    subprocess.run(
        [_ffmpeg(), "-y", "-i", str(src), "-vf", ",".join(filters), "-c:v", "libx264", "-crf", "18", "-c:a", "copy", str(dest)],
        check=True,
        capture_output=True,
        text=True,
        timeout=240,
    )
    return {"mode": "video-restoration", "source": str(src), "output_path": str(dest.resolve()), "filters_applied": filters}


def run_voiceover_video_mode(
    script_text: str,
    prompt: str,
    voice_preset: str = "documentary-narrator",
    language: str = "en",
    preset_id: str = "youtube-documentary",
    aspect_ratio: str = "16:9",
) -> dict[str, Any]:
    """Mode 6: Generate chunked AI narration from script and produce a captioned edited video."""
    work_dir = ROOT_DIR / "projects" / f"vo_{os.getpid()}"
    narration = synthesize_longform_narration(
        script_text=script_text,
        out_dir=work_dir / "voice",
        preset=voice_preset,
        language=language,
    )
    dur = max(8.0, float(narration["total_duration_sec"]) + 1.5)
    return run_autonomous_pipeline(
        prompt=prompt,
        preset_id=preset_id,
        aspect_ratio=aspect_ratio,
        duration_sec=dur,
        language=language,
        voiceover_path=narration["master_wav"],
        script_text=script_text,
        use_remotion=True,
        use_openverse=False,
    )


def run_longform_documentary_mode(
    project_id: str,
    title: str,
    duration: str | float = "60m",
    resolution: str = "1080p",
    fps: int = 24,
    allow_synthetic_stress: bool = False,
) -> dict[str, Any]:
    """Mode 4: Hierarchical long-form documentary assembly (10m-120m) with checkpoints."""
    dur_sec = parse_duration_string(duration)
    w, h = aspect_resolution("16:9", resolution)
    assets = scan_workspace_media()
    proj = build_longform_hierarchy(
        project_id=project_id,
        title=title,
        assets=assets,
        target_duration_sec=dur_sec,
        width=w,
        height=h,
        fps=fps,
        allow_synthetic_stress=allow_synthetic_stress,
    )
    out_mp4 = ROOT_DIR / "outputs" / f"{project_id}_{int(dur_sec)}s.mp4"
    return render_longform_chunked(proj, out_mp4)
