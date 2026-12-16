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
    """Probe & slice highlight windows from a YouTube stream/video into 9:16 Shorts."""
    import json
    import yt_dlp
    from engine.security import validate_http_url

    safe_url = validate_http_url(url, allow_localhost=True)
    dest_dir = Path(out_dir) if out_dir else (ROOT_DIR / "outputs" / "gta6_shorts")
    dest_dir.mkdir(parents=True, exist_ok=True)

    with yt_dlp.YoutubeDL({"skip_download": True, "quiet": True, "noplaylist": True, "js_runtimes": {"node": {}}}) as ydl:
        info = ydl.extract_info(safe_url, download=False) or {}

    vid_id = str(info.get("id") or "stream")
    duration = float(info.get("duration") or 0.0)
    count = max(1, min(12, int(count)))

    # Choose non-overlapping highlight windows from YouTube heatmap/chapters or evenly spaced
    windows: list[tuple[float, float]] = []
    heatmap = info.get("heatmap") or []
    clip_len = max(3.0, min(max_sec, duration if 0 < duration < min_sec else (min_sec + max_sec) / 2.0))
    if isinstance(heatmap, list) and heatmap and duration > 0:
        ranked = sorted(heatmap, key=lambda h: float(h.get("value") or 0.0), reverse=True)
        for h in ranked:
            st = max(0.0, float(h.get("start_time") or 0.0))
            ed = min(duration, st + clip_len)
            if ed - st < 2.0:
                continue
            if all(ed <= w0 or st >= w1 for w0, w1 in windows):
                windows.append((round(st, 2), round(ed, 2)))
            if len(windows) >= count:
                break

    if not windows and duration > 0:
        step = duration / max(1, count)
        for idx in range(count):
            st = round(min(max(0.0, idx * step), max(0.0, duration - min(clip_len, duration))), 2)
            ed = round(min(duration, st + min(clip_len, duration)), 2)
            if ed - st >= 1.0:
                windows.append((st, ed))

    src_mp4 = dest_dir / f"{vid_id}_source.mp4"
    if not src_mp4.exists() or src_mp4.stat().st_size < 1024:
        ydl_dl_opts = {
            "outtmpl": str(dest_dir / f"{vid_id}_source.%(ext)s"),
            "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "merge_output_format": "mp4",
            "noplaylist": True,
            "quiet": True,
            "js_runtimes": {"node": {}},
        }
        with yt_dlp.YoutubeDL(ydl_dl_opts) as ydl:
            dl_info = ydl.extract_info(safe_url, download=True)
            dl_path = Path(ydl.prepare_filename(dl_info))
            mp4_candidate = dl_path.with_suffix(".mp4")
            if mp4_candidate.exists():
                src_mp4 = mp4_candidate
            elif dl_path.exists():
                src_mp4 = dl_path

    clips_out: list[dict[str, Any]] = []
    if src_mp4.exists():
        if not windows:
            meta = probe_media(src_mp4)
            actual_dur = float(meta.get("format", {}).get("duration") or 10.0)
            windows = [(0.0, round(min(actual_dur, max_sec), 2))]

        hw = detect_hardware()
        v_enc = (
            ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19"]
            if hw.preferred_video_encoder == "h264_nvenc"
            else ["-c:v", "libx264", "-preset", "fast", "-crf", "19"]
        )
        for idx, (st, ed) in enumerate(windows, start=1):
            c_dir = dest_dir / f"clip_{idx:02d}"
            prepare_split_vertical_sources(src_mp4, c_dir, st, ed)
            out_short = dest_dir / f"{vid_id}_short_{idx:02d}.mp4"
            facecam = c_dir / "facecam.mp4"
            gameplay = c_dir / "gameplay.mp4"
            audio_wav = c_dir / "audio_master.wav"
            if facecam.exists():
                cmd = [
                    _ffmpeg(), "-y",
                    "-i", str(facecam),
                    "-i", str(gameplay),
                    "-i", str(audio_wav),
                    "-filter_complex", "[0:v]scale=1080:620[top];[1:v]scale=1080:1300:force_original_aspect_ratio=increase,crop=1080:1300[bot];[top][bot]vstack=inputs=2,format=yuv420p[v]",
                    "-map", "[v]", "-map", "2:a",
                    *v_enc, "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(out_short),
                ]
            else:
                cmd = [
                    _ffmpeg(), "-y",
                    "-i", str(gameplay),
                    "-i", str(audio_wav),
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p",
                    "-map", "0:v", "-map", "1:a",
                    *v_enc, "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(out_short),
                ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if res.returncode != 0 and "h264_nvenc" in cmd:
                subprocess.run([x if x != "h264_nvenc" else "libx264" for x in cmd], check=True, capture_output=True, text=True, timeout=180)
            elif res.returncode != 0:
                raise RuntimeError(res.stderr[-400:])

            clips_out.append({
                "index": idx,
                "start_sec": st,
                "end_sec": ed,
                "duration_sec": round(ed - st, 2),
                "has_facecam": bool(facecam and Path(facecam).exists()),
                "output_mp4": str(out_short.resolve()),
            })

    manifest = {
        "video_id": vid_id,
        "title": info.get("title"),
        "duration": duration,
        "requested_count": count,
        "window_range_sec": [min_sec, max_sec],
        "output_dir": str(dest_dir.resolve()),
        "clips": clips_out,
    }
    (dest_dir / "shorts_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
