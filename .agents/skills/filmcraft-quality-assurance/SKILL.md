---
name: filmcraft-quality-assurance
description: Audits every rendered video before completion using FFprobe, OpenCV frame analysis, and FFmpeg audio loudness analysis. Detects black frames, clipped text, aspect ratio errors, missing streams, audio clipping, and subtitle timing issues, triggering auto-repair when defects occur.
---

# FilmCraft Quality Assurance (`agents/quality_assurance.py`)

## Mandatory Pre-Delivery Checks
1. **Container & Stream Validation (`ffprobe`)**: Confirms file exists, non-zero size, valid video + audio streams (unless silent export), exact target width/height, FPS, and duration within tolerance.
2. **Black / Frozen Frame Detection**: Samples frames across the timeline + FFmpeg `blackdetect` / `freezedetect` filters. Flags unintended black frames (>0.4s mid-video) or static dead frames.
3. **Audio Loudness & Clipping (`ebur128` / `astats`)**: Checks integrated LUFS and true peak (`<= -0.5 dBTP`).
4. **Subtitle Sync & Bounds**: Validates SRT/VTT/JSON timestamps against sequence duration and ensures caption safe-zone placement.
5. **Visual Frame Spot-Check**: Extracts representative PNG keyframes into `projects/<id>/qa_frames/` for verification.
6. **Auto-Repair**: Automatically re-muxes, fixes audio normalization/clipping, or re-renders failing segments before returning pass status.
