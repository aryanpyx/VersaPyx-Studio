---
name: versapyx-mcp-bridge
description: Control the live VersaPyx Studio NLE application via MCP tools to generate full videos, import existing videos onto the timeline, trim/split/color-grade/add titles after generation, extract 9:16 YouTube Shorts, and export edited masters.
---

# VersaPyx Studio — Antigravity Live MCP Control

When the user connects Antigravity to **VersaPyx Studio** (via `.mcp.json` or `python -m engine.mcp_server`), every edit immediately syncs over WebSocket (`/ws/studio`) into the running Studio app UI (`http://127.0.0.1:8420` / `http://localhost:5173`).

## Typical Editing Flow After Video Generation
1. Call `studio_status` or `timeline_inspect` to inspect the active NLE timeline and clip IDs.
2. Make surgical edits via:
   - `timeline_split_clip` (razor cut at timestamp)
   - `timeline_trim_clip` (trim duration, in-point, speed, or move across tracks)
   - `timeline_update_clip` (scale, rotation, opacity, exposure/contrast/saturation/temperature/tint, `.cube` LUT preset, titles, lower-thirds, transitions)
   - `timeline_add_clip` / `timeline_delete_clip`
   - `timeline_natural_edit` for quick multi-action instructions
   - `import_video_to_nle` to load any generated or external MP4 for editing
3. Call `render_edited_video` to render the modified timeline through Remotion/FFmpeg + 6-Pass QA + `.fcproj` export without regenerating from scratch.
