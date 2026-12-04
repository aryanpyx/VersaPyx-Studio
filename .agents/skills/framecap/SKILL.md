---
name: framecap
description: Open and sync with Framecap — Caption Studio (browser-based standalone video & SRT subtitle editor) for loading local videos, importing/exporting .srt subtitles, splitting/trimming/merging captions on a visual timeline, customizing global/per-caption styles, checking safe zones, and exporting captioned video.
license: MIT
---

# Framecap — Caption Studio

Integrated inside VersaPyx Studio from `https://github.com/Dare-Devil02/Framecap` (MIT License, Copyright (c) 2026 Abhay Pratap Singh).

## Locations & Endpoints
- Bundled standalone HTML app: `integrations/repos/Framecap/Framecap_Caption_Studio.html` (opens directly in Chrome/Edge without Node/npm/backend)
- VersaPyx Studio route (when API/Studio server is running): `/framecap`
- Python bridge: `integrations/py/framecap_bridge.py` (`probe_framecap`, `parse_srt`, `captions_to_srt`, `export_project_srt_for_framecap`, `import_framecap_srt_to_project`)
- REST endpoints in `engine/server.py`:
  - `GET /framecap` — serves `Framecap_Caption_Studio.html`
  - `GET /api/framecap/status` — readiness telemetry
  - `GET /api/framecap/export-srt/{project_id}` — downloads project's current captions as `.srt`
  - `POST /api/framecap/import-srt` — imports Framecap-edited `.srt` back into `projects/<project_id>/timeline.json`

## Keyboard Shortcuts (Inside Framecap Studio)
- `Space`: Play / Pause
- `ArrowLeft` / `ArrowRight`: Seek 0.1 s (`Shift` + arrow: 1 s)
- `S`: Split selected caption at playhead
- `T`: Trim selected caption to playhead
- `N`: Add caption at playhead
- `Delete`: Delete selected caption
- `Ctrl/Cmd + Z` / `Ctrl/Cmd + Shift + Z`: Undo / Redo
- `F`: Fullscreen preview (`?`: shortcuts help)

## CLI & Programmatic Workflow
```powershell
# Inspect Framecap installation
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec framecap '{"action": "probe"}'

# Export active VersaPyx project captions to .srt for editing in Framecap
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec framecap '{"action": "export_srt", "project_id": "<project_id>"}'

# Import edited .srt from Framecap back into VersaPyx timeline
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec framecap '{"action": "import_srt", "project_id": "<project_id>", "srt_path": "<edited.srt>"}'
```
