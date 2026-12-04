---
name: postiz
description: Schedule, draft, and cross-post edited videos, Shorts/Reels, and captions across YouTube, Instagram, TikTok, LinkedIn, X, Threads, and Bluesky via Postiz Public API v1 (gitroomhq/postiz-app).
license: AGPL-3.0
---

# Postiz — Social Media Publishing & Scheduling Integration

Integrated inside VersaPyx Studio from `https://github.com/gitroomhq/postiz-app` (AGPL-3.0).

## Boundary & License Architecture
- VersaPyx interacts with Postiz strictly over HTTP REST (`/public/v1/*`) or exports schema-compliant `CreatePostDto` offline draft bundles in `outputs/postiz_drafts/`.
- Self-hosted Docker configuration resides in `integrations/repos/postiz-app/docker-compose.yaml`.

## Entrypoints & Routes
- Python bridge: `integrations/py/postiz_bridge.py` (`probe_postiz`, `save_postiz_config`, `list_postiz_integrations`, `list_postiz_posts`, `find_postiz_slot`, `upload_media_to_postiz`, `publish_or_schedule_post`, `delete_postiz_post`)
- FastAPI REST routes:
  - `GET /api/postiz/status` — config status, self-host pointers, and supported social providers
  - `POST /api/postiz/config` — save `base_url` (`POSTIZ_URL`) and `api_key` (`POSTIZ_API_KEY`) locally
  - `GET /api/postiz/integrations` — list connected social channels
  - `GET /api/postiz/posts` — list live scheduled posts and local offline draft bundles
  - `POST /api/postiz/publish` — upload rendered video/image and create/schedule a post (or export offline Postiz bundle when no API key is configured)

## Usage Examples
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec postiz '{"action": "probe"}'
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec postiz '{"action": "publish", "content": "New clip out now", "provider_types": ["youtube", "instagram"], "publish_type": "draft"}'
```
