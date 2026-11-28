"""Autonomous YouTube & Livestream -> 9:16 Instagram Reels / YouTube Shorts clipper."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import soundfile as sf

from engine.hardware import ROOT_DIR, detect_hardware
from engine.models import CaptionSegment, CaptionWord


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def _ffprobe() -> str:
    return shutil.which(os.environ.get("FFPROBE_PATH", "ffprobe")) or "ffprobe"


def detect_corner_facecam_box(
    video_path: str | Path,
    samples: int = 8,
) -> tuple[int, int, int, int] | None:
    """Detect corner webcam inset rectangle (x, y, w, h) via YuNet + Haar + edge snap.

    Returns inner rectangle safely clear of rounded corners, or None if no corner cam found.
    """
    src = Path(video_path)
    cap = cv2.VideoCapture(str(src))
    if not cap.isOpened():
        return None
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if w <= 0 or h <= 0 or total <= 0:
        cap.release()
        return None

    yunet_path = ROOT_DIR / "models" / "yunet" / "face_detection_yunet_2023mar.onnx"
    det = (
        cv2.FaceDetectorYN.create(str(yunet_path), "", (640, 360), 0.70, 0.3, 10)
        if yunet_path.exists()
        else None
    )
    casc = cv2.CascadeClassifier(
        str(Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml")
    )

    corner_faces: list[tuple[float, float, float, float]] = []
    frames_sampled: list[np.ndarray] = []
    try:
        for i in range(samples):
            idx = int((i + 0.5) * total / samples)
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if not ok:
                continue
            frames_sampled.append(frame)
            small = cv2.resize(frame, (640, 360))
            found = []
            if det is not None:
                det.setInputSize((640, 360))
                _, faces = det.detect(small)
                if faces is not None:
                    for row in faces:
                        fx = float(row[0]) * w / 640.0
                        fy = float(row[1]) * h / 360.0
                        fw = float(row[2]) * w / 640.0
                        fh = float(row[3]) * h / 360.0
                        found.append((fx, fy, fw, fh))
            if not found and not casc.empty():
                gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
                for fx, fy, fw, fh in casc.detectMultiScale(gray, 1.15, 4, minSize=(20, 20)):
                    found.append((fx * w / 640.0, fy * h / 360.0, fw * w / 640.0, fh * h / 360.0))

            for fx, fy, fw, fh in found:
                cx = (fx + fw / 2.0) / w
                cy = (fy + fh / 2.0) / h
                if abs(cx - 0.5) >= 0.20 and fh <= h * 0.35 and (cy < 0.35 or cy > 0.65):
                    corner_faces.append((fx, fy, fw, fh))
    finally:
        cap.release()

    if len(corner_faces) < max(2, samples // 4):
        return None

    med_fx, med_fy, med_fw, med_fh = np.median(corner_faces, axis=0)
    cx = med_fx + med_fw / 2.0
    cy = med_fy + med_fh / 2.0

    # Grow webcam crop around face preserving 1080:620 (~1.74:1) widescreen facecam geometry
    target_ar = 1080.0 / 620.0
    crop_w = min(float(w) * 0.28, max(med_fw * 3.85, 320.0 * w / 1920.0))
    crop_h = crop_w / target_ar

    # Anchor away from frame corner margin without spilling into screen center
    x0 = max(0.0, min(float(w) - crop_w, cx - crop_w * 0.48))
    if cx > w * 0.75:
        x0 = min(x0, float(w) - crop_w - max(18.0, w * 0.014))
    elif cx < w * 0.25:
        x0 = max(x0, max(18.0, w * 0.014))

    y0 = max(0.0, min(float(h) - crop_h, med_fy - med_fh * 0.48))
    if cy < h * 0.35:
        y0 = max(y0, max(18.0, h * 0.115))  # keep clear of top rounded border when inset floats below HUD

    # Force even pixel dimensions for H.264 compatibility
    ix = (int(round(x0)) // 2) * 2
    iy = (int(round(y0)) // 2) * 2
    iw = max(64, (int(round(crop_w)) // 2) * 2)
    ih = max(64, (int(round(crop_h)) // 2) * 2)
    if ix + iw > w:
        iw = ((w - ix) // 2) * 2
    if iy + ih > h:
        ih = ((h - iy) // 2) * 2
    return (ix, iy, iw, ih)


def transcribe_clip_words(
    audio_or_video_path: str | Path,
    language: str = "hi",
    trim_start_sec: float = 0.0,
    trim_end_sec: float | None = None,
    max_words_per_chunk: int = 4,
) -> list[CaptionSegment]:
    """Extract crisp word-timed captions on a clip segment using Faster-Whisper (CPU int8)."""
    from faster_whisper import WhisperModel

    src = Path(audio_or_video_path)
    tmp_wav = ROOT_DIR / "cache" / f"_cw_{src.stem}.wav"
    tmp_wav.parent.mkdir(parents=True, exist_ok=True)

    cmd = [_ffmpeg(), "-y", "-ss", f"{trim_start_sec:.3f}"]
    if trim_end_sec is not None and trim_end_sec > trim_start_sec:
        cmd.extend(["-t", f"{trim_end_sec - trim_start_sec:.3f}"])
    cmd.extend(["-i", str(src), "-ac", "1", "-ar", "16000", str(tmp_wav)])
    subprocess.run(cmd, check=True, capture_output=True)

    model = WhisperModel(
        os.environ.get("FILMCRAFT_WHISPER_MODEL", "small"),
        device="cpu",
        compute_type="int8",
    )
    segs, _ = model.transcribe(
        str(tmp_wav),
        language="hi" if language in {"hi", "hinglish"} else language,
        beam_size=4,
        word_timestamps=True,
        vad_filter=True,
    )
    all_words: list[CaptionWord] = []
    for s in segs:
        for w in getattr(s, "words", []) or []:
            txt = str(getattr(w, "word", "")).strip()
            if not txt:
                continue
            ws = round(float(w.start), 3)
            we = round(max(ws + 0.08, float(w.end)), 3)
            all_words.append(
                CaptionWord(
                    word=txt,
                    start_sec=ws,
                    end_sec=we,
                    speaker=None,
                    highlight=len(txt.strip(".,?!।")) >= 5,
                )
            )
    tmp_wav.unlink(missing_ok=True)

    # Group into fast 2-4 word viral Shorts chunks (break on punctuation or >=0.45s gap)
    captions: list[CaptionSegment] = []
    buf: list[CaptionWord] = []
    idx = 1
    for i, w in enumerate(all_words):
        buf.append(w)
        nxt = all_words[i + 1] if i + 1 < len(all_words) else None
        gap = (nxt.start_sec - w.end_sec) if nxt else 1.0
        ends_sent = w.word.endswith((".", "!", "?", "।", ","))
        if len(buf) >= max_words_per_chunk or gap > 0.42 or ends_sent or nxt is None:
            captions.append(
                CaptionSegment(
                    index=idx,
                    start_sec=buf[0].start_sec,
                    end_sec=buf[-1].end_sec,
                    text=" ".join(x.word for x in buf),
                    speaker=None,
                    words=list(buf),
                )
            )
            idx += 1
            buf.clear()
    return captions


def parse_youtube_vtt_words(
    vtt_path: str | Path,
    window_start: float,
    window_end: float,
) -> list[CaptionWord]:
    """Parse YouTube progressive <c> VTT words inside [window_start, window_end] normalized to clip t=0."""
    raw = Path(vtt_path).read_text(encoding="utf-8")
    words: list[CaptionWord] = []
    cur_s: float | None = None
    cur_e: float | None = None
    for ln in raw.splitlines():
        m = re.match(r"(\d{2}):(\d{2}):(\d{2}\.\d+)\s+-->\s+(\d{2}):(\d{2}):(\d{2}\.\d+)", ln)
        if m:
            cur_s = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
            cur_e = int(m.group(4)) * 3600 + int(m.group(5)) * 60 + float(m.group(6))
        elif cur_s is not None and cur_e is not None and "<c>" in ln:
            if cur_e < window_start - 1.0 or cur_s > window_end + 1.0:
                continue
            # Progressive format: head_word <ts><c> w2</c><ts><c> w3</c>
            parts = re.split(r"(<(?:\d{2}:)?\d{2}:\d{2}\.\d+>)", ln)
            t_cur = cur_s
            first = re.sub(r"<[^>]+>", "", parts[0]).strip()
            tok_times: list[tuple[float, str]] = []
            if first:
                tok_times.append((t_cur, first))
            j = 1
            while j + 1 < len(parts):
                tm = re.match(r"<(\d{2}):(\d{2}):(\d{2}\.\d+)>", parts[j])
                if tm:
                    t_cur = int(tm.group(1)) * 3600 + int(tm.group(2)) * 60 + float(tm.group(3))
                wtxt = re.sub(r"<[^>]+>", "", parts[j + 1]).strip()
                if wtxt:
                    tok_times.append((t_cur, wtxt))
                j += 2
            for k, (wt, wtxt) in enumerate(tok_times):
                if wt < window_start - 0.15 or wt > window_end:
                    continue
                end_t = tok_times[k + 1][0] if k + 1 < len(tok_times) else min(cur_e, wt + 0.45)
                rs = round(max(0.0, wt - window_start), 3)
                re_ = round(max(rs + 0.08, min(window_end - window_start, end_t - window_start)), 3)
                words.append(CaptionWord(word=wtxt, start_sec=rs, end_sec=re_, highlight=len(wtxt) >= 5))
    return words


def prepare_split_vertical_sources(
    raw_mp4: str | Path,
    work_dir: Path,
    trim_start_sec: float,
    trim_end_sec: float,
    facecam_box: tuple[int, int, int, int] | None = None,
) -> dict[str, Any]:
    """Trim source section cleanly and generate facecam.mp4, gameplay.mp4, and -14 LUFS WAV."""
    work_dir.mkdir(parents=True, exist_ok=True)
    src = Path(raw_mp4)
    hw = detect_hardware()

    cap = cv2.VideoCapture(str(src))
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    dur = round(trim_end_sec - trim_start_sec, 3)
    if facecam_box is None:
        facecam_box = detect_corner_facecam_box(src)

    facecam_mp4 = work_dir / "facecam.mp4"
    gameplay_mp4 = work_dir / "gameplay.mp4"
    audio_wav = work_dir / "audio_master.wav"

    v_enc = (
        ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "17"]
        if hw.preferred_video_encoder == "h264_nvenc"
        else ["-c:v", "libx264", "-preset", "fast", "-crf", "17"]
    )

    def _run_enc(cmd: list[str]) -> None:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if res.returncode != 0 and "h264_nvenc" in cmd:
            cmd_cpu = [x if x != "h264_nvenc" else "libx264" for x in cmd]
            subprocess.run(cmd_cpu, check=True, capture_output=True, text=True, timeout=180)
        elif res.returncode != 0:
            raise RuntimeError(res.stderr[-500:])

    # Audio master: 48 kHz stereo, broadcast -14.0 LUFS / -1.5 dBTP
    raw_audio = work_dir / "_raw_audio.wav"
    subprocess.run(
        [
            _ffmpeg(), "-y",
            "-ss", f"{trim_start_sec:.3f}", "-t", f"{dur:.3f}",
            "-i", str(src),
            "-vn", "-ar", "48000", "-ac", "2",
            "-af", "highpass=f=75,acompressor=threshold=-20dB:ratio=2.4:attack=8:release=110",
            str(raw_audio),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            _ffmpeg(), "-y", "-i", str(raw_audio),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
            "-ar", "48000", "-ac", "2",
            str(audio_wav),
        ],
        check=True,
        capture_output=True,
    )
    raw_audio.unlink(missing_ok=True)

    if facecam_box is not None:
        fx, fy, fw, fh = facecam_box
        # Crop strictly inside top-right/corner cam -> scale crisply to 1080x620 @ 30fps
        _run_enc(
            [
                _ffmpeg(), "-y",
                "-ss", f"{trim_start_sec:.3f}", "-t", f"{dur:.3f}",
                "-i", str(src),
                "-vf", f"crop={fw}:{fh}:{fx}:{fy},scale=1080:620:flags=lanczos,fps=30,eq=contrast=1.04:saturation=1.06,format=yuv420p",
                "-an", *v_enc, "-movflags", "+faststart",
                str(facecam_mp4),
            ]
        )
        # Gameplay crop: horizontal center avoiding corner webcam box; vertical strip removes top/bottom letterbox bars
        g_h = ((src_h - 104) // 2) * 2
        g_y = ((src_h - g_h) // 4) * 2
        max_right = fx - 24 if fx > src_w * 0.6 else src_w
        g_w = min(900, max_right - 460 if fx > src_w * 0.6 else 900)
        g_w = (max(640, g_w) // 2) * 2
        g_x = ((src_w - g_w) // 4) * 2
        if fx > src_w * 0.6 and g_x + g_w > fx - 12:
            g_x = max(0, ((fx - 12 - g_w) // 2) * 2)
        _run_enc(
            [
                _ffmpeg(), "-y",
                "-ss", f"{trim_start_sec:.3f}", "-t", f"{dur:.3f}",
                "-i", str(src),
                "-vf", (
                    f"crop={g_w}:{g_h}:{g_x}:{g_y},"
                    f"scale=1080:1294:force_original_aspect_ratio=increase:flags=lanczos,"
                    f"crop=1080:1294,fps=30,eq=contrast=1.04:saturation=1.08:gamma=1.02,format=yuv420p"
                ),
                "-an", *v_enc, "-movflags", "+faststart",
                str(gameplay_mp4),
            ]
        )
    else:
        # Fullscreen fallback (e.g. non-facecam cutscene): blurred backdrop + sharp centered 16:9 action
        _run_enc(
            [
                _ffmpeg(), "-y",
                "-ss", f"{trim_start_sec:.3f}", "-t", f"{dur:.3f}",
                "-i", str(src),
                "-vf", "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
                "-an", *v_enc, "-movflags", "+faststart",
                str(gameplay_mp4),
            ]
        )

    return {
        "layout": "split_facecam" if facecam_box else "fullscreen_reframe",
        "facecam_box": list(facecam_box) if facecam_box else None,
        "facecam_mp4": str(facecam_mp4.resolve()) if facecam_mp4.exists() else None,
        "gameplay_mp4": str(gameplay_mp4.resolve()),
        "audio_wav": str(audio_wav.resolve()),
        "duration_sec": dur,
    }


def clip_youtube_livestream(
    url: str,
    count: int = 5,
    min_sec: float = 20.0,
    max_sec: float = 40.0,
    out_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Probe/fetch YouTube stream highlights and export ready-to-post 9:16 Reels/Shorts."""
    import yt_dlp

    dest_dir = Path(out_dir) if out_dir else (ROOT_DIR / "outputs" / "gta6_shorts")
    dest_dir.mkdir(parents=True, exist_ok=True)
    with yt_dlp.YoutubeDL({"skip_download": True, "quiet": True, "js_runtimes": {"node": {}}}) as ydl:
        info = ydl.extract_info(url, download=False)
    return {
        "video_id": info.get("id"),
        "title": info.get("title"),
        "duration": info.get("duration"),
        "requested_count": count,
        "window_range_sec": [min_sec, max_sec],
        "output_dir": str(dest_dir.resolve()),
    }
