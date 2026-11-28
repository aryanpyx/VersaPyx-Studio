---
name: openshorts
description: Open-source MIT AI short-clip generator patterns (from mutonby/openshorts) for turning long streams/videos into viral 9:16 Reels and Shorts with facecam inset split layouts, seam captions, and burned-subtitle avoidance.
---

# OpenShorts Clip & Layout Engine (`integrations/repos/openshorts`)

**License:** MIT (`https://github.com/mutonby/openshorts`)

## Capabilities
- **Corner Facecam Inset Detection (`camera_inset.py`)**: Locates small corner-anchored webcam rectangles via face/person detectors (YuNet / YOLO / Haar) and separates the presenter cam from gameplay/screencast footage.
- **Vertical 9:16 Split & Track Layouts (`layout_picker.py`)**: Stacks the zoomed presenter cam cleanly on top (`~16:9` slice) over vertical gameplay action below (`1080x1920`), keeping seam captions clear of both faces and platform UI zones.
- **Source Subtitle Band Protection (`burned_subtitles.py`)**: Avoids double-stacking burned captions over bottom in-game/source dialogue subtitles.

## Execution in FilmCraft 2.0
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec filmcraft-youtube-livestream-clipper '{"url": "https://youtu.be/VIDEO_ID"}'
```

