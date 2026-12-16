# VersaPyx Studio — Automated Verification & Test Report (`TEST_REPORT.md`)

All results below were observed **after the final source edit** across the entire workspace without skipped assertions or mocked test outcomes for passing claims.

## Executive Summary

| Verification Suite | Scope | Result | Timing / Key Output |
|---|---|---|---|
| TypeScript Compiler (`npm run typecheck`) | `tsc --noEmit` across `studio/` & `compositions/` | **PASS** (exit 0) | 0 errors |
| Vite Production Bundle (`npm run build`) | React 19 UI + Remotion Player + Studio Ops (`dist/`) | **PASS** (exit 0) | 2,226 modules built in 3.37 s (`dist/index.html`, `dist/assets/index-DLtK1kVX.js`, `dist/assets/index-B2-VWVb-.css`) |
| Node / WebGL / Browser Smoke (`npm run test:node`) | Three.js, Three.Quarks, GSAP, Tweakpane, Remotion, Playwright Chromium | **PASS** (exit 0) | `NODE SMOKE TESTS PASSED` |
| Desktop Runtime Check (`python -m engine.desktop_app --check`) | `dist/`, PyWebView WebView2, `.ico` icon, `:8420` check | **PASS** (exit 0) | `"ok": true, "dist_built": true, "pywebview_available": true, "icon_ico_exists": true` |
| Unslop Stylesheet Gate (`audit_ui_html("studio/src/styles.css")`) | Dark + Light UI stylesheet slop check | **PASS** | `severity: none`, `score_100: 100`, `sign_count: 0` |
| Full Pytest Integration Suite (`8` modules) | DB, security, router, DAG workflows, orchestrator, 78 FastAPI endpoints, Playwright E2E, Unslop, Framecap, yt-dlp, AutoClip, Postiz, ZONOS3-Mini, Lemo-Opuscar, NLE MCP, Long-form/4K/Multilingual | **41 PASSED, 0 FAILED** | Completed in **747.19 s (12m 27s)** |

## Complete 41-Test Matrix (Verified Post-Final-Edit)

### 1. Platform Architecture, Security, DAG & Playwright UI (`tests/test_platform_architecture.py` — 6/6)
- `test_sqlite_db_and_212_skill_schemas` — **PASSED**: Verified SQLite WAL database (`data/versapyx.db`), all **212** registered skills populated with non-empty `description`, `version`, `execution_method`, `input_schema`, `output_schema`, `dependencies`, and `"verified"` `safety_status`, plus workflow seeding and `set_skill_enabled` roundtrips.
- `test_security_guards_and_secret_protection` — **PASSED**: Verified path blocking on `.env`, `.git/HEAD`, `data/versapyx.db`, `cache/postiz_config.json`, `../../Windows/win.ini`; `sanitize_project_id` rejection of traversal patterns; SSRF scheme/metadata blocking; Windows DPAPI encrypt/decrypt + masked `list_preferences`; Postiz API keys not written in plaintext JSON; `audit_skill_markdown` unsafe doc detection; HTML XSS escaping in `build_unslop_story_html`.
- `test_router_precision_skill_exec_and_search` — **PASSED**: Verified regex word-boundary fix (`"build a dark documentary reel"` no longer triggers `"unslop"`), non-stub operational dispatch across `filmcraft-remotion`, `filmcraft-ffmpeg`, `filmcraft-blender`, `filmcraft-quality-assurance`, `filmcraft-master-director`, `versapyx-mcp-bridge`, and empty `[]` on nonexistent semantic media search queries.
- `test_workflow_dag_and_ai_orchestrator_gates` — **PASSED**: Verified sequential/parallel DAG execution with SQLite `execution_logs` tracking, orchestrator `needs_clarification` on missing stream URLs, and orchestrator `awaiting_approval` pause/resume via SQLite `approvals`.
- `test_fastapi_hardening_and_new_platform_api` — **PASSED**: Verified `403` on `.env` / `cache/postiz_config.json` / outside workspace file downloads, `422` on invalid project IDs, `403` execution block when a skill is toggled disabled in SQLite (`POST /api/skills/{id}/toggle`), `GET /api/workflows`, `GET /api/metrics` (`skills_total == 212`), `POST /api/settings`, `GET /api/logs`, `GET /api/jobs`, and `POST /api/antigravity/test-mcp`.
- `test_playwright_ui_all_workspaces_and_theme` — **PASSED**: Verified live Playwright headless Chromium navigation across all **6 Workspaces** (`AI Create`, `Shorts & Clip`, `Edit NLE`, `Color & Scopes`, `Audio & Deliver`, `Studio Ops`), all **5+ Studio Ops views**, and **Dark/Light theme** toggle (`data-theme="light"` / `"dark"`) with 0 page errors.

### 2. Unslop UI Craft & Product Promo Integration (`tests/test_unslop_integration.py` — 5/5)
- `test_unslop_probe_and_registries` — **PASSED**
- `test_unslop_audit_ui_html_and_studio_css` — **PASSED** (`styles.css` scores `100/100` with `0` slop signs)
- `test_unslop_live_snapshot_and_audit` — **PASSED**
- `test_unslop_promo_plan_timeline_and_story_video` — **PASSED**
- `test_unslop_pipeline_e2e_routing_and_api` — **PASSED**

### 3. Framecap Caption Studio & SRT Sync (`tests/test_framecap_integration.py` — 4/4)
- `test_framecap_probe_and_registries` — **PASSED**
- `test_framecap_srt_roundtrip_and_speaker_words` — **PASSED**
- `test_framecap_project_sync_skill_and_api` — **PASSED**
- `test_framecap_html_renders_cleanly_in_playwright` — **PASSED**

### 4. yt-dlp, AutoClip & Postiz Bridges (`tests/test_ytdlp_autoclip_postiz.py` — 5/5)
- `test_probes_and_synced_registries` — **PASSED**
- `test_ytdlp_extract_download_skill_and_api` — **PASSED** (verified against live local HTTP server after URL validation hardening)
- `test_autoclip_zero_key_produce_skill_and_api` — **PASSED**
- `test_postiz_offline_and_live_mock_api` — **PASSED**
- `test_skill_routing_mcp_and_ui_craft` — **PASSED**

### 5. Zyphra ZONOS3-Mini & Lemo-Opuscar (`tests/test_zonos3_lemo_integration.py` — 7/7)
- `test_lemo_opuscar_probe_and_100_styles` — **PASSED** (`99+` styles indexed)
- `test_lemo_opuscar_still_render` — **PASSED**
- `test_zonos3_probe_languages_and_registry` — **PASSED** (`44` languages mapped; cold-import probe verified with 60s timeout)
- `test_zonos3_rust_textnorm_live` — **PASSED**
- `test_zonos3_http_v2_and_consent_gate` — **PASSED**
- `test_zonos3_graceful_fallback_without_weights_or_server` — **PASSED**
- `test_skill_routing_and_synced_registries` — **PASSED**

### 6. Built-In NLE Editor & Antigravity MCP Server (`tests/test_studio_nle_mcp.py` — 2/2)
- `test_mcp_server_tools_and_status` — **PASSED** (`>= 19` registered MCP tools; currently `21` active tools)
- `test_import_split_trim_grade_undo_and_export` — **PASSED** (split, trim, speed, LUT grading, undo/redo, FFmpeg export)

### 7. Desktop Software, Security & Playwright Live UI (`tests/test_studio_e2e_polish.py` — 2/2)
- `test_desktop_software_exe_installer_and_antigravity_apis` — **PASSED** (EdgeWebView2 live window check, `VersaPyxStudio.exe`, `VersaPyxStudio-LauncherSetup.exe`, hardened `403` outside-workspace rejection)
- `test_live_studio_ui_all_workspaces_and_antigravity_in_playwright` — **PASSED**

### 8. FilmCraft 2.0 Autonomous Rendering & Stress Suite (`tests/test_filmcraft2_suite.py` — 10/10)
- `test_skills_registry_and_router` — **PASSED**
- `test_01_and_15_short_15s_mixed_video_and_six_pass_qa` — **PASSED**
- `test_02_60s_cinematic_aftermovie` — **PASSED**
- `test_03_to_07_longform_hierarchy_and_120m_stress` — **PASSED**
- `test_08_multilingual_voice_en_hi_hinglish` — **PASSED**
- `test_09_multicam_audio_sync` — **PASSED**
- `test_10_interrupted_render_recovery` — **PASSED**
- `test_11_and_12_cpu_and_gpu_compatibility` — **PASSED**
- `test_13_1080p_and_4k_export` — **PASSED**
- `test_14_repurposing_and_multi_aspect` — **PASSED**

## Known Quarantines & External Constraints
- **Speech models offline / gated**: `syntts` (HF repo disabled 401), `indic-voice` (incomplete HF weights/LFS pointers), `indic-tts` (conflicting Coqui/numpy pins), `chatterbox` weights optional, `zonos3-mini` weights downloaded lazily on demand; local `kokoro` + `windows-sapi-offline` verified and active.
- **`models/indic_tiny_tts_hindi`**: Weights exist on disk without an active runtime adapter; documented transparently in `MODEL_REGISTRY.json`.
- **Optional daemons / commercial licenses**: `postiz` (`AGPL-3.0`), `openshorts/cloud/` (excluded commercial source-available directory), `lxgic-clipper` daemon, `clipsai` (uninstalled ML deps), and proprietary GSAP/Remotion team licensing are documented in `SECURITY_AND_LICENSES.md`.
