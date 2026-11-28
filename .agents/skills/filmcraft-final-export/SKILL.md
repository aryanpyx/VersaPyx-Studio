---
name: filmcraft-final-export
description: Delivers final validated MP4/HEVC/WebM/GIF/PNG exports, multi-aspect social renders (16:9, 9:16, 1:1), subtitle sidecars, license attribution manifest, and optional native FilmCraft .fcproj project files for opening inside filmcraft.exe.
---

# FilmCraft Final Export (`agents/rendering_engine.py` & `integrations/py/fcproj_bridge.py`)

## Delivery Checklist
1. Output video exists in `outputs/` and passed `filmcraft-quality-assurance`.
2. Subtitle sidecars (`.srt`, `.vtt`, `.json`) exported alongside video when captions exist.
3. Audio & asset attribution report (`attribution.json` / `CREDITS.txt`) saved in project folder.
4. Native `.fcproj` file optionally generated in `projects/<id>/project.fcproj` so the user can open and fine-tune the sequence directly inside `filmcraft.exe`.
5. Structured `export_report.json` logged with codec, encoder (`h264_nvenc` or `libx264`), render duration, LUFS, and QA verdict.
