# VersaPyx Studio — REST & WebSocket API Documentation (`API_DOCUMENTATION.md`)

Base URL (local runtime): `http://127.0.0.1:8420` (Vite dev proxy forwards `/api`, `/files`, `/framecap`, and `/ws` transparently on `http://127.0.0.1:5173`).

> **Security Model**
> - CORS restricts cross-origin calls to `127.0.0.1` / `localhost` origins.
> - `/api/download` and `/api/media/file` enforce `resolve_safe_workspace_path(..., block_sensitive=True)` and reject `.env`, `.git/`, SQLite databases, and `cache/postiz_config.json` with `403`, and reject missing paths with `404`.
> - Project-scoped routes validate `project_id` via `sanitize_project_id()` (`422` on path traversal or invalid characters).
> - URL-accepting routes (`yt-dlp`, YouTube Clipper, Unslop, Postiz) enforce `validate_http_url(..., allow_localhost=True)`, blocking `file://`, `javascript:`, and `169.254.169.254` metadata targets.

---

## Endpoint Index (78 Verified Routes)

### 1. System Health, Metrics, Settings & Approvals

| Method | Path | Handler | Description |
|---|---|---|---|
| `GET` | `/api/health` | `health` | Returns `status`, API version, and cached `hardware` telemetry (`HardwareProfile`). |
| `GET` | `/api/metrics` | `api_metrics` | Returns live hardware metrics, SQLite entity counts (`projects`, `skills_total`, `skills_enabled`, `workflows`, `jobs_total`, `jobs_active`, `jobs_failed`, `outputs`, `pending_approvals`), and recent outputs. |
| `GET` | `/api/system/capabilities` | `api_system_capabilities` | Summarizes desktop executable availability, tool registry, preset counts, and hardware capabilities. |
| `GET` | `/api/settings` | `api_get_settings` | Lists workspace preferences from SQLite with secret values masked via `mask_secret()`. |
| `POST` | `/api/settings` | `api_set_setting` | Body `{ key, value, is_secret? }`. Encrypts secrets using Windows DPAPI (`protect_secret`) in SQLite. |
| `GET` | `/api/approvals` | `api_list_approvals` | Optional `?status=pending\|approved\|rejected`. Lists gated operator approval requests. |
| `POST` | `/api/approvals/{approval_id}/resolve` | `api_resolve_approval` | Body `{ approved: bool }`. Approves or rejects a pending sensitive operation. |
| `GET` | `/api/logs` | `api_list_logs` | Optional `?limit=100&entity_type=...`. Reads structured SQLite `execution_logs`. |

### 2. Skills Engine, Workflows & AI Orchestrator

| Method | Path | Handler | Description |
|---|---|---|---|
| `GET` | `/api/skills` | `get_skills` | Merges `SKILL_REGISTRY.json` (212 skills) with SQLite enablement and safety status. |
| `POST` | `/api/skills/{skill_id}/run` | `run_skill_endpoint` | Runs an enabled skill through `run_skill_guarded()`. Returns `403` if skill is disabled. |
| `POST` | `/api/skills/{skill_id}/toggle` | `toggle_skill_endpoint` | Body `{ enabled: bool }`. Enables or disables a skill in SQLite. |
| `GET` | `/api/workflows` | `api_list_workflows` | Lists template and custom workflows stored in SQLite. |
| `POST` | `/api/workflows` | `api_upsert_workflow` | Body `{ workflow_id?, name, description?, steps: [...], is_template? }`. Validates and saves a workflow. |
| `DELETE` | `/api/workflows/{workflow_id}` | `api_delete_workflow` | Deletes a workflow by ID (`404` if missing). |
| `POST` | `/api/workflows/{workflow_id}/run` | `api_run_workflow` | Executes a DAG workflow synchronously or queues it in the bounded `ThreadPoolExecutor` when `async_job: true`. |
| `POST` | `/api/orchestrate` | `api_orchestrate` | Body `{ instruction, project_id?, inputs?, approval_id?, execute? }`. Plans multi-skill DAG workflows, requests clarification when required inputs are absent, and pauses at `awaiting_approval` for external/destructive operations. |

### 3. Production Pipeline, Jobs & Storyboard Planning

| Method | Path | Handler | Description |
|---|---|---|---|
| `GET` | `/api/presets` | `get_presets` | Returns 20 core presets, 30 editorial style profiles, and 8 color grading presets. |
| `POST` | `/api/plan` | `preview_plan` | Runs Creative Director storyboard planning, skill routing, and `estimate_render_budget()`. |
| `POST` | `/api/render` | `start_render` | Queues a full `run_autonomous_pipeline()` production job on the bounded worker pool (`{ job_id }`). |
| `GET` | `/api/jobs` | `list_all_jobs` | Lists persisted SQLite + active in-memory jobs ordered newest first. |
| `GET` | `/api/jobs/{job_id}` | `job_status` | Fetches status, progress percentage, result payload, or error for a job. |
| `POST` | `/api/jobs/{job_id}/cancel` | `cancel_job` | Signals cooperative cancellation in memory and SQLite `jobs`. |
| `POST` | `/api/jobs/{job_id}/retry` | `retry_job` | Re-submits a failed render request under a fresh `job_id`. |
| `WEBSOCKET` | `/ws/jobs/{job_id}` | `ws_job` | Pushes live JSON job status frames until `completed`, `failed`, or `cancelled`. |

### 4. Media Library, Voice Synthesis & Openverse Audio

| Method | Path | Handler | Description |
|---|---|---|---|
| `GET` | `/api/media` | `list_media` | Scans `Raw Clips/`, `Raw Images/`, and `inputs/*` using stat-cached analysis. |
| `GET` | `/api/search` | `search_media` | Keyword + FAISS/embedding media index search; returns `[]` on zero match. |
| `POST` | `/api/upload` | `upload_media` | Multipart media upload routed into `inputs/<category>/` with immediate asset analysis. |
| `GET` | `/api/media/file` | `stream_media_file` | Query `?path=...`. Safe workspace streaming (`403` sensitive, `404` missing). |
| `GET` | `/api/download` | `download_output` | Query `?path=...`. Safe workspace file download (`403` sensitive, `404` missing). |
| `GET` | `/api/voice/presets` | `get_voice_presets` | Lists narrator presets and installed TTS provider statuses. |
| `POST` | `/api/voice/synthesize` | `synth_voice` | Generates speech audio WAV via local/cloud TTS engine and returns `audio_url`. |
| `GET` | `/api/openverse/audio` | `search_openverse_audio` | Queries Openverse API v1 and filters for verified commercial open licenses. |
| `GET` | `/api/memory` | `get_memory` | Reads workspace production memory outcomes and user feedback history. |
| `POST` | `/api/memory/feedback` | `post_feedback` | Records user feedback note into `cache/production_memory.json`. |

### 5. Interactive NLE Timeline, Antigravity MCP & Desktop Launcher

| Method | Path | Handler | Description |
|---|---|---|---|
| `GET` | `/api/projects` | `list_projects` | Enumerates project metadata and resolved preview URLs. |
| `GET` | `/api/projects/{project_id}/timeline` | `get_project_timeline` | Loads `timeline.json` with resolved media preview URLs (`422` invalid ID, `404` missing). |
| `GET` | `/api/projects/{project_id}/review` | `get_project_review` | Returns or runs 6-pass review report (`FFprobe`, anti-slop, LUT parity, loudness). |
| `POST` | `/api/projects/{project_id}/open-desktop` | `open_desktop` | Launches project `.fcproj` inside native `filmcraft.exe`. |
| `GET` | `/api/studio/active` | `get_studio_active` | Returns active project timeline, `.mcp.json`, registered MCP tools, and recent WebSocket events. |
| `POST` | `/api/studio/notify` | `studio_notify` | Broadcasts external MCP timeline/render events to connected WebSocket Studio clients. |
| `WEBSOCKET` | `/ws/studio` | `ws_studio` | Persistent bidirectional broadcast socket syncing MCP actions into the Studio UI. |
| `GET` | `/api/antigravity/status` | `api_antigravity_status` | Reports `.mcp.json` configuration, MCP tool count (`21`), and connected WS clients. |
| `POST` | `/api/antigravity/test-mcp` | `api_antigravity_test_mcp` | Executes live self-test against `engine.mcp_server` tools and returns latency telemetry. |
| `POST` | `/api/timeline/import` | `api_import_video_timeline` | Imports MP4/video with automatic cut detection onto NLE tracks. |
| `PUT` | `/api/timeline/{project_id}` | `api_save_timeline` | Saves full timeline payload with undo snapshot and SQLite project sync. |
| `POST` | `/api/timeline/{project_id}/split` | `api_split_clip` | Razor splits `clip_id` at `at_sec`. |
| `POST` | `/api/timeline/{project_id}/trim` | `api_trim_clip` | Updates clip timing, duration, `source_in_sec`, `speed`, or track. |
| `POST` | `/api/timeline/{project_id}/clip/add` | `api_add_clip` | Inserts video, image, or text overlay clip onto `V1`/`V2`. |
| `PATCH` | `/api/timeline/{project_id}/clip/{clip_id}` | `api_update_clip` | Patches clip color grade, motion overlay, camera motion, transition, or audio gain. |
| `PATCH` | `/api/timeline/{project_id}/global` | `api_update_timeline_global` | Updates `color_preset`, `aspect_ratio`, `captions`, `audio_mix`, `vfx_global`, `markers`, or `visual_adjustments`. |
| `DELETE` | `/api/timeline/{project_id}/clip/{clip_id}` | `api_delete_clip` | Deletes a clip with optional `ripple=true`. |
| `POST` | `/api/timeline/{project_id}/undo` | `api_undo_timeline` | Steps back one timeline revision (`timeline_history.json`). |
| `POST` | `/api/timeline/{project_id}/redo` | `api_redo_timeline` | Re-applies undone timeline revision. |
| `POST` | `/api/timeline/{project_id}/copilot` | `api_copilot_edit` | Applies natural-language timeline commands (split, speed, LUT, aspect, mute). |
| `POST` | `/api/timeline/{project_id}/render` | `api_render_edited_timeline` | Queues re-render of the edited NLE timeline into final MP4/HEVC/WebM/GIF + `.fcproj`. |

### 6. External Bridge Routes (`yt-dlp`, AutoClip, Postiz, Framecap, Unslop, Clipper)

| Method | Path | Handler | Description |
|---|---|---|---|
| `POST` | `/api/repurpose` | `api_repurpose` | Reformats source video into `9:16` / `1:1` target aspect ratio. |
| `POST` | `/api/restore` | `api_restore_video` | Conservative denoise / deinterlace / upscale pipeline via FFmpeg. |
| `GET` | `/api/clipper/shorts` | `api_list_shorts` | Lists `shorts_manifest.json` outputs under `outputs/`. |
| `POST` | `/api/clipper/youtube` | `api_clip_youtube` | Queues automated heatmap/chapter slicing + 9:16 facecam split Shorts export. |
| `POST` | `/api/unslop/audit` | `api_unslop_audit` | Runs static Unslop UI quality check on HTML/CSS or workspace file path. |
| `POST` | `/api/unslop/snapshot` | `api_unslop_snapshot` | Captures live browser snapshot and visual hierarchy audit via Playwright. |
| `POST` | `/api/unslop/story` | `api_unslop_story` | Renders multi-pass Unslop before/after product promo story video. |
| `GET` | `/framecap` | `serve_framecap_studio` | Serves `Framecap_Caption_Studio.html` directly inside the local origin. |
| `GET` | `/api/framecap/status` | `api_framecap_status` | Probes Framecap HTML bundle installation status. |
| `GET` | `/api/framecap/export-srt/{project_id}` | `api_framecap_export_srt` | Downloads `.srt` subtitle tracks for external editing in Framecap. |
| `POST` | `/api/framecap/import-srt` | `api_framecap_import_srt` | Imports edited `.srt` text or safe workspace file path back into `timeline.json`. |
| `GET` | `/api/ytdlp/status` | `api_ytdlp_status` | Probes installed `yt-dlp` package version, binary path, and EJS runtime. |
| `POST` | `/api/ytdlp/probe-url` | `api_ytdlp_probe_url` | Extracts stream formats, subtitles, and metadata from validated HTTP(S) URLs. |
| `POST` | `/api/ytdlp/download` | `api_ytdlp_download` | Downloads media & subtitles synchronously or via background worker pool (`async_job`). |
| `GET` | `/api/autoclip/status` | `api_autoclip_status` | Returns AutoClip templates, target platforms, and catalog state. |
| `POST` | `/api/autoclip/prepare` | `api_autoclip_prepare` | Prepares raw clip metadata, keyframes, or transcription for AutoClip flows. |
| `POST` | `/api/autoclip/render` | `api_autoclip_render` | Produces platform-formatted short clips + optional publish kits. |
| `GET` | `/api/postiz/status` | `api_postiz_status` | Checks Postiz configuration, DPAPI-stored token presence, and optional live ping. |
| `POST` | `/api/postiz/config` | `api_postiz_config` | Saves Postiz base URL and encrypts API key via Windows DPAPI into SQLite `preferences`. |
| `GET` | `/api/postiz/integrations` | `api_postiz_integrations` | Lists connected social channels from Postiz Public API v1. |
| `GET` | `/api/postiz/posts` | `api_postiz_posts` | Lists scheduled/drafted posts from Postiz API. |
| `POST` | `/api/postiz/publish` | `api_postiz_publish` | Publishes or schedules media posts (`draft`, `schedule`, `now`) via Postiz REST API. |
| `DELETE` | `/api/postiz/posts/{post_id}` | `api_postiz_delete` | Removes a scheduled Postiz post by ID. |
