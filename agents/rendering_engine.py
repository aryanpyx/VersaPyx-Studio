"""Agent 09: Rendering Agent.

Coordinates pre-processed clip normalization, Remotion motion-graphics compositing,
Blender/Manim special renders, FFmpeg fallback/transcoding across MP4/HEVC/WebM/GIF/PNG,
hardware GPU acceleration, parallel clip prep, and automatic retry recovery.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

from engine.hardware import HardwareProfile, ROOT_DIR
from engine.models import TimelineClip, TimelineSpec
from integrations.py.ffmpeg_engine import render_clip_segment, transcode_output


def _prepare_clip_worker(
    args: tuple[TimelineClip, TimelineSpec, Path, bool],
) -> tuple[str, str]:
    clip, timeline, seg_dir, use_nvenc = args
    out_seg = seg_dir / f"{clip.clip_id}.mp4"
    if clip.asset_path and Path(clip.asset_path).exists() and clip.asset_kind in {"video", "image"}:
        render_clip_segment(
            src=clip.asset_path,
            dst=out_seg,
            width=timeline.width,
            height=timeline.height,
            fps=timeline.fps,
            duration_sec=clip.duration_sec,
            source_in_sec=clip.source_in_sec,
            asset_kind=clip.asset_kind,
            camera_motion=clip.camera_motion,
            reframe_center=clip.reframe_center,
            speed=clip.speed,
            stabilize=clip.stabilize,
            vf_color=str(clip.color_grade.get("ffmpegFilter") or ""),
            lut_path=clip.color_grade.get("lutPath"),
            use_nvenc=use_nvenc,
        )
        return clip.clip_id, str(out_seg.resolve())
    return clip.clip_id, ""


def _render_ffmpeg_fallback(
    timeline: TimelineSpec,
    segment_map: dict[str, str],
    audio_path: Path,
    out_mp4: Path,
    use_nvenc: bool,
) -> Path:
    """Deterministic FFmpeg fallback compositor if Remotion Chromium is unavailable."""
    ffmpeg = shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"
    concat_list = out_mp4.parent / "concat_clips.txt"
    valid_segs: list[Path] = []
    for clip in timeline.clips:
        seg = segment_map.get(clip.clip_id)
        if seg and Path(seg).exists():
            valid_segs.append(Path(seg))
        else:
            # Generate stylized brand/title slate segment
            slate = out_mp4.parent / f"{clip.clip_id}_slate.mp4"
            bg = timeline.palette.get("background", "#090D16").lstrip("#")
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    f"color=c=0x{bg}:s={timeline.width}x{timeline.height}:r={timeline.fps}:d={clip.duration_sec:.3f}",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(slate),
                ],
                check=True,
                capture_output=True,
            )
            valid_segs.append(slate)

    concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in valid_segs) + "\n", encoding="utf-8")
    v_enc = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19"] if use_nvenc else ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]
    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_list),
        "-i",
        str(audio_path),
        "-shortest",
        *v_enc,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=240)
    return out_mp4


def render_project(
    timeline: TimelineSpec,
    audio_path: Path,
    hw: HardwareProfile,
    work_dir: Path,
    out_path: Path,
    export_format: str = "mp4-h264",
    use_remotion: bool = True,
    progress_cb: Callable[[int, str], None] | None = None,
) -> dict:
    """Prepare segments, render via Remotion (with FFmpeg fallback), mux audio, and export target format."""
    def emit(pct: int, msg: str) -> None:
        if progress_cb:
            progress_cb(pct, msg)

    seg_dir = work_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    use_nvenc = hw.preferred_video_encoder == "h264_nvenc"

    emit(20, f"Preparing {len(timeline.clips)} graded & reframed segments (concurrency={hw.recommended_concurrency})")
    jobs = [(clip, timeline, seg_dir, use_nvenc) for clip in timeline.clips]
    segment_map: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=hw.recommended_concurrency) as pool:
        for cid, seg_path in pool.map(_prepare_clip_worker, jobs):
            if seg_path:
                segment_map[cid] = seg_path

    # Build Remotion timeline props using local static HTTP/file references
    remotion_timeline = timeline.model_dump()
    remotion_timeline["preparedAudioPath"] = str(audio_path.resolve())
    for c in remotion_timeline["clips"]:
        if c["clip_id"] in segment_map:
            c["preparedSegmentPath"] = segment_map[c["clip_id"]]
            # Prepared segments are already trimmed from source_in_sec and speed-adjusted by FFmpeg.
            c["source_in_sec"] = 0.0
            c["speed"] = 1.0

    props_path = work_dir / "remotion_props.json"
    props_path.write_text(json.dumps(remotion_timeline, indent=2), encoding="utf-8")

    master_mp4 = work_dir / "master_composited.mp4"
    renderer_used = "remotion"

    if use_remotion and hw.node_available:
        emit(55, "Rendering Remotion motion graphics & Three.js VFX composite")
        npx_bin = shutil.which("npx") or "npx"
        cmd = [
            npx_bin,
            "tsx",
            str(ROOT_DIR / "scripts" / "render_remotion.ts"),
            "--props",
            str(props_path),
            "--out",
            str(master_mp4),
            "--concurrency",
            str(hw.recommended_concurrency),
        ]
        kw: dict[str, object] = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
        res = subprocess.run(cmd, cwd=str(ROOT_DIR), capture_output=True, text=True, timeout=480, shell=False, **kw)  # type: ignore[arg-type]
        if res.returncode != 0 or not master_mp4.exists() or master_mp4.stat().st_size < 4096:
            emit(70, f"Remotion render fell back to FFmpeg compositor ({res.stderr[-250:]})")
            renderer_used = "ffmpeg-fallback"
            _render_ffmpeg_fallback(timeline, segment_map, audio_path, master_mp4, use_nvenc)
    else:
        renderer_used = "ffmpeg-direct"
        emit(60, "Rendering FFmpeg timeline composite")
        _render_ffmpeg_fallback(timeline, segment_map, audio_path, master_mp4, use_nvenc)

    emit(85, f"Transcoding final export ({export_format})")
    final_out = transcode_output(
        src_video=master_mp4,
        out_path=out_path,
        fmt=export_format,
        fps=timeline.fps,
        width=timeline.width,
        height=timeline.height,
        use_nvenc=use_nvenc,
    )
    emit(92, "Render finished; handing off to Quality Assurance")
    return {
        "output_path": str(final_out),
        "master_path": str(master_mp4),
        "renderer_used": renderer_used,
        "encoder": hw.preferred_video_encoder,
        "props_path": str(props_path),
    }
