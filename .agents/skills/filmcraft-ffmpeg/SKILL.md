---
name: filmcraft-ffmpeg
description: Executes hardware-accelerated (NVENC) and CPU-fallback FFmpeg video assembly, filter_complex compositing, speed ramping, stabilization, smart cropping, 3D LUT grading, audio mixing, proxy generation, and multi-format transcoding.
---

# FilmCraft FFmpeg Engine (`integrations/py/ffmpeg_engine.py`)

## Capabilities
- **Hardware Detection**: Probes `h264_nvenc` / `hevc_nvenc` availability and falls back seamlessly to `libx264` / `libx265` on unsupported codecs or pixel formats.
- **Supported Outputs**: MP4 (H.264 / H.265), WebM (VP9), GIF (palettegen/paletteuse), PNG image sequences.
- **Resolutions & Rates**: 720p, 1080p, 1440p, 4K across `16:9`, `9:16`, `1:1` at `24`, `30`, `60` FPS.
- **Proxy Pipeline**: Generates fast `960px` edit proxies in `previews/` while always rendering final exports from original full-resolution media.
