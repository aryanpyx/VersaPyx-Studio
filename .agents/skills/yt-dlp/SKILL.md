---
name: yt-dlp
description: Download, inspect, and extract subtitles/chapters/heatmaps from YouTube, Twitch, Bilibili, Kick, X, and thousands of video/audio sources into VersaPyx Studio via yt-dlp.
license: Unlicense
---

# yt-dlp Media Downloader & Extractor

Integrated inside VersaPyx Studio from `https://github.com/yt-dlp/yt-dlp` (Unlicense).

## Capabilities & Entrypoints
- Python bridge: `integrations/py/ytdlp_bridge.py` (`probe_ytdlp`, `extract_media_info`, `download_media`)
- Active environment binary: `.venv/Scripts/yt-dlp.exe` (`yt-dlp` + `yt-dlp-ejs` + Node JS runtime + `ffmpeg`)
- FastAPI REST routes:
  - `GET /api/ytdlp/status` — version, binary, EJS, Node, and FFmpeg readiness
  - `POST /api/ytdlp/probe-url` — inspect metadata, formats, chapters, heatmaps, and subtitle tracks
  - `POST /api/ytdlp/download` — queue download (video MP4 or MP3 audio + `.srt`/`.vtt` subtitles) into `Raw Clips/downloads`

## Usage Examples
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec yt-dlp '{"action": "probe"}'
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec yt-dlp '{"action": "info", "url": "https://www.youtube.com/watch?v=..."}'
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec yt-dlp '{"action": "download", "url": "https://www.youtube.com/watch?v=...", "audio_only": false}'
```
