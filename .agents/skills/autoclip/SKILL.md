---
name: autoclip
description: Local-first AI long-to-short video clipping, smart reframing, subtitle alignment, cover generation, and publish-kit ZIP packaging via AutoClip (zhouxiaoka/autoclip).
license: MIT
---

# AutoClip — Local-First AI Clipping & Publish Kit Engine

Integrated inside VersaPyx Studio from `https://github.com/zhouxiaoka/autoclip` (MIT License).

## Capabilities & Entrypoints
- Cloned source & MCP server: `integrations/repos/autoclip/backend/mcp_server.py`
- Python bridge: `integrations/py/autoclip_bridge.py` (`probe_autoclip`, `list_autoclip_catalog`, `prepare_autoclip_media`, `render_autoclip_plan`, `autoclip_local_produce`)
- Built-in local templates: `cinema`, `editorial`, `news`, `street`
- Supported target platforms: `shorts`, `reels`, `tiktok`, `douyin`, `xiaohongshu`, `bilibili`, `youtube_long`
- FastAPI REST routes:
  - `GET /api/autoclip/status` — availability, templates, and platform strategies
  - `POST /api/autoclip/prepare` — zero-LLM Step 1 ingest + local transcript/keyframe extraction
  - `POST /api/autoclip/render` — one-step or plan-based rendering into multi-platform clips, typographic covers, and `.zip` publish kits

## Usage Examples
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec autoclip '{"action": "probe"}'
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec autoclip '{"action": "catalog"}'
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec autoclip '{"action": "produce", "source": "Raw Clips/sample.mp4", "platforms": ["shorts", "reels"], "template": "editorial"}'
```
