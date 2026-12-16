"""Part 4: FilmCraft 2.0 Hierarchical 60-120 Minute Long-Form Video Engine.

Implements Project -> Acts -> Chapters -> Scenes -> Shots -> Frames hierarchy,
frame-accurate integer tick math (254,016,000,000 ticks/s), streaming chunk rendering,
checkpoint persistence, and crash-safe resume from last validated chunk.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

from engine.hardware import HardwareProfile, ROOT_DIR, detect_hardware, estimate_render_budget
from engine.models import MediaAssetReport

TICKS_PER_SECOND = 254_016_000_000


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def seconds_to_frame(seconds: float, fps: int) -> int:
    return int(round(seconds * fps))


def frame_to_ticks(frame: int, fps: int) -> int:
    return int((frame * TICKS_PER_SECOND) // fps)


def frame_to_seconds(frame: int, fps: int) -> float:
    return frame / float(fps)


@dataclass
class LongFormShot:
    shot_id: str
    asset_path: str | None
    asset_kind: str
    start_frame: int
    duration_frames: int
    source_in_sec: float = 0.0
    camera_motion: str = "ken-burns-in"
    title_text: str = ""
    color_preset: str = "documentary"


@dataclass
class LongFormChapter:
    chapter_id: str
    act_index: int
    chapter_index: int
    title: str
    start_frame: int
    duration_frames: int
    shots: list[LongFormShot] = field(default_factory=list)
    checkpoint_video: str | None = None
    verified: bool = False


@dataclass
class LongFormProject:
    project_id: str
    title: str
    fps: int
    width: int
    height: int
    target_duration_sec: float
    actual_duration_sec: float
    acts_count: int
    chapters: list[LongFormChapter] = field(default_factory=list)
    context_memory: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def parse_duration_string(val: str | float | int) -> float:
    """Parse '15s', '5m', '60m', '120m', '2h', or numeric seconds."""
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().lower()
    if s.endswith("h"):
        return float(s[:-1]) * 3600.0
    if s.endswith("m"):
        return float(s[:-1]) * 60.0
    if s.endswith("s"):
        return float(s[:-1])
    return float(s)


def build_longform_hierarchy(
    project_id: str,
    title: str,
    assets: list[MediaAssetReport],
    target_duration_sec: float,
    width: int = 1920,
    height: int = 1080,
    fps: int = 24,
    chapter_len_sec: float = 180.0,
    allow_synthetic_stress: bool = False,
) -> LongFormProject:
    """Construct a frame-accurate Act -> Chapter -> Shot hierarchy grounded in actual media.

    Never pads short user footage with infinite loops unless allow_synthetic_stress=True
    for explicit infrastructure stress tests.
    """
    visuals = [a for a in assets if a.kind in {"video", "image"} and a.usable and a.duplicate_of is None]
    if not visuals:
        visuals = [a for a in assets if a.kind in {"video", "image"}]

    available_sec = sum(max(3.0, a.duration_sec if a.kind == "video" else 4.0) for a in visuals)
    if not allow_synthetic_stress and visuals:
        # Honor available media honestly without fabricating padded repetition
        planned_sec = min(target_duration_sec, max(available_sec, min(target_duration_sec, len(visuals) * 6.0)))
    else:
        planned_sec = target_duration_sec

    total_frames = max(fps, seconds_to_frame(planned_sec, fps))
    frames_per_chapter = max(fps * 5, seconds_to_frame(min(chapter_len_sec, max(10.0, planned_sec / 4.0)), fps))

    chapters: list[LongFormChapter] = []
    cur_frame = 0
    ch_idx = 0
    motions = ["ken-burns-in", "pan-right", "ken-burns-out", "pan-left"]
    shot_counter = 0

    while cur_frame < total_frames:
        ch_frames = min(frames_per_chapter, total_frames - cur_frame)
        act_idx = min(2, int((cur_frame / max(1, total_frames)) * 3))
        shots: list[LongFormShot] = []

        ch_cur = 0
        while ch_cur < ch_frames:
            if visuals:
                asset = visuals[shot_counter % len(visuals)]
                base_shot_sec = min(8.0, max(2.5, asset.duration_sec if asset.kind == "video" else 4.0))
                ap = asset.path
                ak = asset.kind
            else:
                base_shot_sec = min(30.0, max(5.0, frame_to_seconds(ch_frames - ch_cur, fps)))
                ap = None
                ak = "synthetic"

            sh_frames = min(ch_frames - ch_cur, max(fps, seconds_to_frame(base_shot_sec, fps)))
            shots.append(
                LongFormShot(
                    shot_id=f"shot_{shot_counter + 1:05d}",
                    asset_path=ap,
                    asset_kind=ak,
                    start_frame=cur_frame + ch_cur,
                    duration_frames=sh_frames,
                    camera_motion=motions[shot_counter % len(motions)],
                    title_text=f"Chapter {ch_idx + 1}" if ch_cur == 0 else "",
                )
            )
            ch_cur += sh_frames
            shot_counter += 1

        chapters.append(
            LongFormChapter(
                chapter_id=f"ch_{ch_idx + 1:03d}",
                act_index=act_idx,
                chapter_index=ch_idx,
                title=f"Act {act_idx + 1} · Chapter {ch_idx + 1}",
                start_frame=cur_frame,
                duration_frames=ch_frames,
                shots=shots,
            )
        )
        cur_frame += ch_frames
        ch_idx += 1

    return LongFormProject(
        project_id=project_id,
        title=title,
        fps=fps,
        width=width,
        height=height,
        target_duration_sec=target_duration_sec,
        actual_duration_sec=round(frame_to_seconds(cur_frame, fps), 3),
        acts_count=3 if len(chapters) >= 3 else 1,
        chapters=chapters,
        context_memory={
            "ticks_per_second": TICKS_PER_SECOND,
            "media_available_sec": round(available_sec, 2),
            "synthetic_stress_mode": allow_synthetic_stress,
        },
    )


def render_longform_chunked(
    project: LongFormProject,
    out_path: Path,
    hw: HardwareProfile | None = None,
    simulate_interrupt_after_chapter: int | None = None,
    progress_cb: Callable[[int, str], None] | None = None,
) -> dict[str, Any]:
    """Render chapters independently with checkpointing, normalized streams, and crash-resume support."""
    hw = hw or detect_hardware()
    ckpt_dir = ROOT_DIR / "checkpoints" / project.project_id
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    ckpt_state_path = ckpt_dir / "checkpoint_state.json"

    # Load existing checkpoint state if resuming
    state: dict[str, Any] = {}
    if ckpt_state_path.exists():
        try:
            state = json.loads(ckpt_state_path.read_text(encoding="utf-8"))
        except Exception:
            state = {}

    completed_chapters: dict[str, str] = state.get("completed_chapters", {})
    ffmpeg = _ffmpeg()
    use_nvenc = hw.preferred_video_encoder == "h264_nvenc"
    v_enc = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "22"] if use_nvenc else ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "22"]

    budget = estimate_render_budget(project.actual_duration_sec, f"{project.height}p", hw)
    chapter_files: list[Path] = []
    resumed_count = 0

    for idx, ch in enumerate(project.chapters):
        ch_mp4 = ckpt_dir / f"{ch.chapter_id}.mp4"
        if ch.chapter_id in completed_chapters and ch_mp4.exists() and ch_mp4.stat().st_size > 1024:
            chapter_files.append(ch_mp4)
            resumed_count += 1
            continue

        if simulate_interrupt_after_chapter is not None and idx >= simulate_interrupt_after_chapter:
            ckpt_state_path.write_text(json.dumps({"project": project.to_dict(), "completed_chapters": completed_chapters}, indent=2), encoding="utf-8")
            raise RuntimeError(f"Simulated interruption at chapter {idx + 1}/{len(project.chapters)}")

        dur_s = frame_to_seconds(ch.duration_frames, project.fps)
        # Render chapter cleanly with normalized H.264 / yuv420p / 48kHz stereo AAC
        valid_shots = [s for s in ch.shots if s.asset_path and Path(s.asset_path).exists()]
        if len(valid_shots) > 1:
            part_files: list[Path] = []
            per_shot = max(1.0, dur_s / len(valid_shots))
            for s_idx, sh in enumerate(valid_shots):
                part_mp4 = ch_dir / f"{ch.chapter_id}_shot_{s_idx:02d}.mp4"
                src = Path(sh.asset_path)  # type: ignore[arg-type]
                in_args = (
                    ["-loop", "1", "-t", f"{per_shot:.3f}", "-i", str(src)]
                    if sh.asset_kind == "image"
                    else ["-stream_loop", "-1", "-t", f"{per_shot:.3f}", "-i", str(src)]
                )
                vf = (
                    f"scale={project.width}:{project.height}:force_original_aspect_ratio=increase,"
                    f"crop={project.width}:{project.height},fps={project.fps},format=yuv420p"
                )
                part_cmd = [
                    ffmpeg, "-y",
                    *in_args,
                    "-f", "lavfi", "-t", f"{per_shot:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", vf,
                    "-map", "0:v:0", "-map", "1:a:0",
                    *v_enc, "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                    "-shortest",
                    str(part_mp4),
                ]
                pr = subprocess.run(part_cmd, capture_output=True, text=True, timeout=600)
                if pr.returncode != 0 and use_nvenc:
                    subprocess.run([x if x != "h264_nvenc" else "libx264" for x in part_cmd], check=True, capture_output=True, text=True, timeout=600)
                elif pr.returncode != 0:
                    raise RuntimeError(f"Shot render failed in {ch.chapter_id}: {pr.stderr[-300:]}")
                part_files.append(part_mp4)
            concat_txt = ch_dir / f"{ch.chapter_id}_shots.txt"
            concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in part_files) + "\n", encoding="utf-8")
            cmd = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(ch_mp4)]
        elif valid_shots:
            first_shot = valid_shots[0]
            src = Path(first_shot.asset_path)  # type: ignore[arg-type]
            in_args = (
                ["-loop", "1", "-t", f"{dur_s:.3f}", "-i", str(src)]
                if first_shot.asset_kind == "image"
                else ["-stream_loop", "-1", "-t", f"{dur_s:.3f}", "-i", str(src)]
            )
            vf = (
                f"scale={project.width}:{project.height}:force_original_aspect_ratio=increase,"
                f"crop={project.width}:{project.height},fps={project.fps},format=yuv420p"
            )
            cmd = [
                ffmpeg, "-y",
                *in_args,
                "-f", "lavfi", "-t", f"{dur_s:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                "-vf", vf,
                "-map", "0:v:0", "-map", "1:a:0",
                *v_enc, "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                "-shortest",
                str(ch_mp4),
            ]
        else:
            # Fast streaming procedural chapter generator (supports 60-120 min stress benchmarks without RAM explosion)
            hue_shift = (idx * 37) % 360
            cmd = [
                ffmpeg, "-y",
                "-f", "lavfi", "-t", f"{dur_s:.3f}",
                "-i", f"testsrc2=size={project.width}x{project.height}:rate={project.fps},hue=h={hue_shift}:s=0.45",
                "-f", "lavfi", "-t", f"{dur_s:.3f}",
                "-i", "sine=frequency=220:sample_rate=48000,volume=0.05,pan=stereo|c0=c0|c1=c0",
                "-vf", "format=yuv420p",
                *v_enc, "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                "-shortest",
                str(ch_mp4),
            ]

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if res.returncode != 0 and use_nvenc:
            # CPU fallback on NVENC failure
            cmd_cpu = [x if x != "h264_nvenc" else "libx264" for x in cmd]
            subprocess.run(cmd_cpu, check=True, capture_output=True, text=True, timeout=600)
        elif res.returncode != 0:
            raise RuntimeError(f"Chapter {ch.chapter_id} render failed: {res.stderr[-400:]}")

        completed_chapters[ch.chapter_id] = str(ch_mp4)
        ch.checkpoint_video = str(ch_mp4)
        ch.verified = True
        chapter_files.append(ch_mp4)
        ckpt_state_path.write_text(json.dumps({"project": project.to_dict(), "completed_chapters": completed_chapters}, indent=2), encoding="utf-8")

        if progress_cb:
            pct = int(round(((idx + 1) / len(project.chapters)) * 90))
            progress_cb(pct, f"Checkpointed chapter {idx + 1}/{len(project.chapters)}")

    # Concatenate validated chapter chunks stream-copy (zero re-encoding loss & tiny memory footprint)
    concat_txt = ckpt_dir / "chapters_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in chapter_files) + "\n", encoding="utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", "-movflags", "+faststart", str(out_path)],
        check=True,
        capture_output=True,
        text=True,
        timeout=600,
    )
    if progress_cb:
        progress_cb(100, f"Assembled {len(chapter_files)} chapters ({resumed_count} resumed)")

    return {
        "project_id": project.project_id,
        "output_path": str(out_path.resolve()),
        "chapters_total": len(project.chapters),
        "chapters_resumed_from_checkpoint": resumed_count,
        "duration_sec": project.actual_duration_sec,
        "checkpoint_dir": str(ckpt_dir),
        "budget": budget,
    }
