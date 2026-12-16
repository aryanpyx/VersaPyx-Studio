# Backend Architecture — VersaPyx Studio

## 1. Layer Breakdown
1. **API & Security Edge (`engine/server.py`, `engine/security.py`)**:
   - Validates all `project_id` inputs, restricts local file reads/downloads (`is_relative_to(ROOT_DIR)` + explicit denylist for `.env`, `*secret*`, `*token*`, `*session*`, `data/*.db`, `cache/postiz_config.json`, `.git`), blocks unsafe `file://` and cloud-metadata SSRF targets, escapes FFmpeg/HTML interpolations, and restricts CORS to localhost/WebView origins (`127.0.0.1`, `localhost`, `null`).
   - Maps domain exceptions cleanly (`FileNotFoundError -> 404`, `PermissionError -> 403`, `ValueError -> 422`).
2. **State & Persistence Facade (`engine/db/database.py`)**:
   - Thread-safe SQLite WAL backend storing jobs, execution logs, skills, workflows, approvals, preferences, outputs, assets, and projects while mirroring project timelines cleanly to `projects/<id>/` for backward compatibility and `.fcproj` interop.
3. **Centralized Execution & Queue (`ThreadPoolExecutor`, `skill_exec.py`, `workflow_engine.py`, `orchestrator.py`)**:
   - Bounded worker pool sized from `hardware.recommended_concurrency` (`1–4` workers) prevents RAM/VRAM exhaustion on 4 GB GPUs.
   - Cooperative cancellation checks (`is_job_cancelled(job_id)`) propagate across pipeline, video clipping, yt-dlp download, workflow steps, and NLE exports.
   - All skill invocations validate DB `enabled` status, `required_permissions`, parameter types, and sanitized `SKILL.md` manifests before executing.
4. **Adapter Layer (`integrations/py/*.py` & `agents/*.py`)**:
   - Isolated wrappers interface external repos and CLIs cleanly without mutating upstream code.
   - Windows subprocess invocations use `CREATE_NO_WINDOW` to prevent console flashes inside GUI mode.
5. **Real-Time Telemetry & Logs (`_broadcast_studio_event`, `/ws/jobs/{job_id}`, `/ws/studio`)**:
   - Broadcasts job progress, NLE timeline updates, approval requests, and workflow step events in real time to Studio UI tabs while writing structured records into SQLite `execution_logs`.
