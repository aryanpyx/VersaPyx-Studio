---
name: filmcraft-youtube-livestream-clipper
description: End-to-end autonomous FilmCraft 2.0 skill for ingesting YouTube streams/VODs via yt-dlp, scoring viral 20-40s highlights from audio hype + excitement transcripts + YouTube heatmaps/comments, detecting gaming facecam insets with YuNet/YOLO/OpenCV, rendering 1080x1920 9:16 Shorts/Reels via Remotion + FFmpeg NVENC, and verifying EBU R128 loudness and safe zones.
---

# FilmCraft YouTube & Livestream Clipper (`engine/clipper/youtube_clipper.py`)

**Category:** Core Addon — Multi-Clip Viral Shorts & Instagram Reels Extraction

## Activation Conditions
- Activated automatically by `filmcraft-dynamic-skill-router` when a prompt contains a YouTube/stream URL or requests clipping multiple Reels/Shorts (`9:16`, `20-40s`, livestream highlights).

## Integrated Tools & Upstream Skills
- `yt-dlp` (`Unlicense`) + `yt-dlp-ejs` + Node.js runtime: metadata, heatmap/Most Replayed, VTT captions, comments, targeted `--download-sections` 1080p stream fetch.
- `youtube-clipper` (`op7418/Youtube-clipper-skill`, `MIT`), `lxgic-clipper` (`MIT`), `openshorts` (`MIT`), `clipsai` (`MIT`).
- `Faster-Whisper` / `WhisperX`, `Librosa`, `PySceneDetect`, `OpenCV YuNet` (`face_detection_yunet_2023mar.onnx`), `Ultralytics YOLOv8`, `FFmpeg NVENC`, and `Remotion`.

## Executable Entrypoint
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec filmcraft-youtube-livestream-clipper '{"url": "https://youtu.be/VIDEO_ID", "count": 5, "min_sec": 20, "max_sec": 40}'
```

## Quality Standards
- Every exported vertical clip MUST be `1080x1920` (`9:16`), strictly `20.0s–40.0s`, EBU R128 `-14.0 LUFS` (`<= -1.0 dBTP`), `0` black frames, and platform-safe caption positioning clearing both facecam and Reels/Shorts bottom UI (`>= 320px` above bottom edge or along split seam).
