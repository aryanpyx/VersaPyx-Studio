# Security, Hardening & License Compliance Specification

## 1. Security Controls Implemented & Enforced (`engine/security.py`)

| Threat Vector | Vulnerability Identified in Audit | Concrete Control Implemented |
|---|---|---|
| **Sensitive File Download Exposure** | `/api/download` & `/api/media/file` checked `ROOT_DIR` containment only, exposing `.env`, `cache/postiz_config.json`, `scripts/*secret*`, `data/*.db` | Explicit blocked-path policy (`BLOCKED_DOWNLOAD_PATTERNS` blocking `.env*`, `*secret*`, `*token*`, `*session*`, `data/*.db`, `cache/postiz_config.json`, `.git/**`) paired with strict `resolve().is_relative_to()` allowlist. |
| **Path Traversal via IDs / Params** | Unvalidated `project_id`, `srt_path`, `output_dir`, `video_path`, `media_paths` | `sanitize_project_id()` regex (`^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$`), `ensure_safe_output_dir()` + `ensure_safe_input_path()` containment inside authorized workspace folders. |
| **SSRF / Local `file://` Probe** | `ytdlp_bridge.py` permitted `file://`; `unslop_bridge.py` / `openverse_client.py` accepted unvalidated URLs | Strict `validate_http_url()` enforcing `http`/`https` schemes and blocking `file://`, `javascript:`, `data:`, and cloud metadata `169.254.0.0/16` endpoints. |
| **Plaintext API Key Storage** | `cache/postiz_config.json` saved `POSTIZ_API_KEY` in plaintext | Protected local credential storage (`engine/security.py::protect_secret`/`unprotect_secret` via Windows DPAPI `CryptProtectData` fallback + SQLite `preferences.is_secret`), never returned unmasked over API. |
| **HTML / FFmpeg / Shell Injection** | Unescaped `build_unslop_story_html`, single-quote unescaped `lut3d`, `shell=True` in `rendering_engine.py`, arbitrary `SKILL.md` commands | `html.escape()` on all interpolated promo fields; safe `lut3d` path sanitization; `shell=False` (`shutil.which("npx")`) in `rendering_engine.py`; untrusted `SKILL.md` scanner flagging dangerous shell/eval directives + disabled skill gate. |
| **CORS & Destructive Approval** | Wide-open `allow_origins=["*"]` with unauthenticated remote triggers | CORS restricted cleanly to local origin patterns (`http://127.0.0.1:*`, `http://localhost:*`, `null` WebView2); optional bearer token (`VERSAPYX_API_TOKEN`); SQLite `approvals` gate required for live Postiz publish & destructive project deletions. |

## 2. License Compatibility & Usage Governance

### Open-Source & Copyleft Separation
- **MIT / Apache-2.0 / Unlicense / ISC / BSD (Safe Core)**: FastAPI, React, Three.js, Three.Quarks, Manim, AutoClip, Framecap, ZONOS3-Mini code, yt-dlp, Librosa, WhisperX, `VersaPyxStudio.exe`.
- **GPL-2+/3+ Binaries (Subprocess Boundary Only)**: `ffmpeg.exe` (Gyan.dev GPLv3), `blender.exe` (Blender 5.3 GPLv3+), optional Python `mutagen` (GPLv2+). Never statically or dynamically linked into VersaPyx Python/TS code; invoked strictly over CLI.
- **AGPL-3.0 Isolation**: `integrations/repos/postiz-app` is isolated via HTTP REST `/public/v1/*` (`integrations/py/postiz_bridge.py`) and local offline JSON bundles.

### Non-Commercial, Attribution & Commercial Thresholds
- **CC-BY-4.0 Attribution Required**:
  - `unslop` (Damir Sokolovsky / `@heydamir`)
  - `lemo-opuscar` demos (CC-BY-4.0)
  - `models/indic_tiny_tts_hindi` acoustic weights (credit author + AI4Bharat Rasa)
  - Openverse `by` / `by-sa` audio (`audio_license.json` provenance sidecar verified by Pass 6 QA)
- **Strict Non-Commercial / Proprietary Exclusions**:
  - **`lemo-opuscar` `STYLE.md` / prompts (`CC-BY-NC-4.0`)**: Excluded from SaaS/commercial product bundling; may only author your own/client films unless separately licensed.
  - **`openshorts/cloud/`**: Proprietary OpenShorts commercial license — excluded from builds and runtime.
  - **`motionmaxxing` bundled GSAP 3.12.5**: GreenSock Standard "No Charge" license restricts competing visual animation authoring tools.
  - **`remotion@4.0.547`**: Requires paid Remotion Company License for teams/entities with `>=4` people.
  - **`praxy/data/references/`**: Redistributes commercial TTS reference clips; **excluded** from distribution.
  - **`syntts`**: Missing `LICENSE` file; **excluded** cleanly.
- **Pickle Deserialization Caution**: Upstream `chatterbox/vc.py`, `indic-tts/main.py`, and several `ZONOS3-Mini` utilities call `torch.load` without `weights_only=True`. Only load trusted/verified local checkpoints inside isolated paths; active runtime paths (`chatterbox/mtl_tts.py`, `indicvoice`) enforce `weights_only=True`.
