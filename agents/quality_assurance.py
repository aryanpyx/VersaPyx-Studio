"""Agent 10: Quality Assurance Agent.

Audits rendered videos using FFprobe, FFmpeg blackdetect/freezedetect/ebur128, and OpenCV
frame sampling. Extracts QA frames, validates specs, and performs automatic repair when needed.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np

from engine.models import CaptionSegment, QAReport
from integrations.py.ffmpeg_engine import probe_media


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def _analyze_ebur128(video_path: Path) -> tuple[float | None, float | None]:
    cmd = [_ffmpeg(), "-i", str(video_path), "-af", "ebur128=peak=true", "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    txt = res.stderr
    lufs = None
    tp = None
    m_i = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", txt)
    m_tp = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", txt)
    if m_i:
        lufs = float(m_i[-1])
    if m_tp:
        tp = float(m_tp[-1])
    return lufs, tp


def _detect_black_segments(video_path: Path) -> int:
    cmd = [_ffmpeg(), "-i", str(video_path), "-vf", "blackdetect=d=0.45:pix_th=0.08", "-an", "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return len(re.findall(r"black_start:", res.stderr))


def _extract_qa_frames(video_path: Path, qa_dir: Path, count: int = 5) -> tuple[list[str], int]:
    qa_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return [], 1
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    paths: list[str] = []
    frozen = 0
    prev_gray = None

    for idx in range(count):
        frame_no = min(max(0, total - 1), int((idx + 0.5) / count * max(1, total)))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no)
        ok, frame = cap.read()
        if not ok or frame is None:
            continue
        out_png = qa_dir / f"qa_frame_{idx + 1:02d}.png"
        cv2.imwrite(str(out_png), frame)
        paths.append(str(out_png))
        gray = cv2.cvtColor(cv2.resize(frame, (160, 90)), cv2.COLOR_BGR2GRAY)
        if prev_gray is not None and float(np.mean(np.abs(gray.astype(np.float32) - prev_gray.astype(np.float32)))) < 0.35:
            frozen += 1
        prev_gray = gray
    cap.release()
    return paths, frozen


def inspect_and_repair(
    video_path: str | Path,
    expected_width: int,
    expected_height: int,
    expected_duration_sec: float,
    qa_dir: Path,
    captions: list[CaptionSegment] | None = None,
    auto_repair: bool = True,
) -> QAReport:
    """Run comprehensive FFprobe, OpenCV, and loudness QA on a rendered video."""
    p = Path(video_path)
    errors: list[str] = []
    warnings: list[str] = []
    repairs: list[str] = []

    if not p.exists() or p.stat().st_size < 1024:
        return QAReport(
            passed=False,
            output_path=str(p),
            errors=["Output video file missing or empty"],
        )

    meta = probe_media(p)
    size_bytes = p.stat().st_size
    dur = float(meta.get("format", {}).get("duration") or 0.0)
    v_stream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)

    if not v_stream:
        errors.append("No video stream detected in output")
        return QAReport(passed=False, output_path=str(p), file_size_bytes=size_bytes, errors=errors)

    w = int(v_stream.get("width") or 0)
    h = int(v_stream.get("height") or 0)
    v_codec = str(v_stream.get("codec_name") or "")
    a_codec = str(a_stream.get("codec_name") or "") if a_stream else ""
    rfr = v_stream.get("r_frame_rate") or "30/1"
    num, den = (rfr.split("/") + ["1"])[:2]
    fps = round(float(num) / max(1.0, float(den)), 2)

    ar_ok = (w == expected_width and h == expected_height)
    if not ar_ok:
        errors.append(f"Resolution mismatch: got {w}x{h}, expected {expected_width}x{expected_height}")

    dur_ok = abs(dur - expected_duration_sec) <= max(1.5, expected_duration_sec * 0.12)
    if not dur_ok:
        warnings.append(f"Duration variance: got {dur:.2f}s vs target {expected_duration_sec:.2f}s")

    black_count = _detect_black_segments(p)
    if black_count > 1:
        warnings.append(f"Detected {black_count} black segment(s) > 0.45s")

    lufs, tp = _analyze_ebur128(p) if a_stream else (None, None)
    if auto_repair and a_stream and tp is not None and tp > -0.2:
        # Auto-repair audio clipping
        repaired = p.with_name(p.stem + "_repaired" + p.suffix)
        subprocess.run(
            [_ffmpeg(), "-y", "-i", str(p), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", str(repaired)],
            check=True,
            capture_output=True,
            timeout=120,
        )
        repaired.replace(p)
        repairs.append("Normalized clipping audio peak via loudnorm")
        lufs, tp = _analyze_ebur128(p)

    sub_ok = True
    if captions:
        for cap_seg in captions:
            if cap_seg.start_sec >= cap_seg.end_sec or cap_seg.start_sec > dur + 0.5:
                sub_ok = False
                warnings.append(f"Subtitle segment #{cap_seg.index} outside timeline bounds")
                break

    qa_frames, frozen = _extract_qa_frames(p, qa_dir, count=5)
    if not qa_frames:
        errors.append("Failed to decode frames from exported video")

    passed = len(errors) == 0 and ar_ok and len(qa_frames) > 0
    return QAReport(
        passed=passed,
        output_path=str(p.resolve()),
        file_size_bytes=size_bytes,
        width=w,
        height=h,
        fps=fps,
        duration_sec=round(dur, 3),
        video_codec=v_codec,
        audio_codec=a_codec,
        black_frames_detected=black_count,
        frozen_segments=frozen,
        audio_integrated_lufs=lufs,
        audio_true_peak_db=tp,
        aspect_ratio_ok=ar_ok,
        duration_ok=dur_ok,
        subtitle_sync_ok=sub_ok,
        qa_frames=qa_frames,
        warnings=warnings,
        errors=errors,
        repairs_applied=repairs,
    )
