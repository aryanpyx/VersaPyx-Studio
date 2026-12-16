# VersaPyx Studio — Repository & Bridge Integration Guide (`INTEGRATION_GUIDE.md`)

All external repositories live read-only under `integrations/repos/*` and are accessed strictly through typed wrapper adapters in `integrations/py/*` or Node CLIs, keeping upstream code untouched.

## Integration Matrix (Live Verified Status)

| Repository | Wrapper / Bridge | Execution Boundary | Integration State | Notes & Constraints |
|---|---|---|---|---|
| **yt-dlp** | [ytdlp_bridge.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/ytdlp_bridge.py) | Python API + `.venv/Scripts/yt-dlp.exe` | **Active** | URL scheme hardened via `validate_http_url()` (blocks `file://`, allows localhost tests). |
| **AutoClip** | [autoclip_bridge.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/autoclip_bridge.py) | Python subprocess / FFmpeg adapter | **Active** | Platform presets (`youtube_shorts`, `instagram_reels`, `tiktok`, etc.) & publish kits. |
| **Postiz (`postiz-app`)** | [postiz_bridge.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/postiz_bridge.py) | HTTP REST client (`AGPL-3.0` boundary) | **Active** | API key stored encrypted via Windows DPAPI in SQLite `preferences` (`cache/postiz_config.json` never writes plaintext secret). |
| **Unslop (`heydamir/unslop`)** | [unslop_bridge.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/unslop_bridge.py) | Node + Playwright Chromium CLI (`snapshot.mjs`, `story.mjs`) | **Active** | Escapes injected story strings via `html.escape()` and checks file targets via `resolve_safe_workspace_path()`. |
| **Framecap** | [framecap_bridge.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/framecap_bridge.py) | Local HTML studio served at `/framecap` + SRT parser | **Active** | Two-way SRT sync with `timeline.json`; path reads validated via `resolve_safe_workspace_path()`. |
| **Lemo-Opuscar** | [lemo_opuscar.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/lemo_opuscar.py) | Isolated repo venv + Playwright Chromium | **Active** | 99+ procedural film styles (`STYLE.md` docs `CC-BY-NC-4.0`, code `MIT`). |
| **Zyphra ZONOS3-Mini** | [zonos3_client.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/zonos3_client.py) | Isolated Python 3.12 venv + local HTTP server (`:1919`) | **Active (lazy weights)** | Rust text normalization verified; falls back to Kokoro/SAPI automatically when `:1919` server/weights are offline. |
| **Blender Skills + Blender 5.3** | [blender_runner.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/blender_runner.py) | Subprocess CLI (`tools/blender/.../blender.exe -b`) | **Active** | Generates beveled 3D titles/stings; 34 `blender-*` skills registered & routable. |
| **Remotion 4 + Three.js + Three.Quarks** | [render_remotion.ts](file:///c:/Users/aryan/Downloads/Video%20Editing/scripts/render_remotion.ts) | Node (`npx tsx`) without `shell=True` | **Active** | Real-time NLE Player preview + headless MP4 compositing + FFmpeg NVENC fallback. |
| **Motionmaxxing / Cinetic / Anidoodle / MG-Styles-15 / Huashu / Motion-Design / Reanimate** | Skill prompts & Remotion templates | `.agents/skills/*/SKILL.md` + motion templates | **Active (Patterns)** | Curves/rules inform `motion_graphics.py` and `FilmCraftMaster.tsx`. Note GSAP (`motionmaxxing` bundle) & Remotion company licensing terms for commercial deployments >=4 seats. |
| **Openverse** | [openverse_client.py](file:///c:/Users/aryan/Downloads/Video%20Editing/integrations/py/openverse_client.py) | REST API `api.openverse.org/v1/audio/` | **Active** | Filters strictly for commercial open licenses (`CC0`, `PDM`, `BY`, `BY-SA`), writes `.license.json` attribution sidecar. |
| **OpenShorts** | [youtube_clipper.py](file:///c:/Users/aryan/Downloads/Video%20Editing/engine/clipper/youtube_clipper.py) | Split-layout & caption patterns (`MIT` core only) | **Patterns Integrated** | Upstream `cloud/` directory has commercial source-available restriction and is strictly excluded. |
| **YouTube Clipper Skill / LXGIC Clipper** | `.agents/skills/` + [youtube_clipper.py](file:///c:/Users/aryan/Downloads/Video%20Editing/engine/clipper/youtube_clipper.py) | Skill guidance + native `clip_youtube_livestream()` | **Active (Native Python)** | Standalone Node daemon from `lxgic-clipper` stays external/optional; VersaPyx handles YouTube highlight clipping natively. |
| **Praxy** | [engine/voice/engine.py](file:///c:/Users/aryan/Downloads/Video%20Editing/engine/voice/engine.py) | Editable Python normalizer + decoding config | **Active** | Supplies `indic-num2words` normalization and decoding parameters; non-Hindi commercial reference clips excluded. |
| **Chatterbox** | [engine/voice/engine.py](file:///c:/Users/aryan/Downloads/Video%20Editing/engine/voice/engine.py) | Optional cached weights (`models/chatterbox_v3`) | **Cached / Optional** | Kokoro (82M Apache-2.0) + Windows SAPI serve as primary always-on local engines. |
| **Indic-Voice / SynTTS / Indic-TTS / ClipsAI** | Quarantined in [MODEL_REGISTRY.json](file:///c:/Users/aryan/Downloads/Video%20Editing/MODEL_REGISTRY.json) & [TOOL_REGISTRY.json](file:///c:/Users/aryan/Downloads/Video%20Editing/TOOL_REGISTRY.json) | Excluded from runtime defaults | **Quarantined** | Broken upstream weights/HF 401 (`syntts`, `indic-voice`), conflicting legacy Coqui deps (`indic-tts`), or missing heavyweight deps (`clipsai`). |
| **Orphaned Model Weights (`models/indic_tiny_tts_hindi`)** | Documented in `MODEL_REGISTRY.json` | Unused disk artifact | **Orphaned (Documented)** | Preserved on disk; Kokoro & Windows SAPI provide working Hindi narration. |

## Adding a New Integration Adapter Safely

1. Clone the repository under `integrations/repos/<name>` without editing workspace core paths.
2. Add an adapter module in `integrations/py/<name>_bridge.py` that:
   - validates all external URLs through `engine.security.validate_http_url()`,
   - constrains filesystem arguments with `engine.security.resolve_safe_workspace_path()`,
   - stores any credentials exclusively via `engine.db.set_preference(..., is_secret=True)`.
3. Register its capability metadata in `.agents/skills/<name>/SKILL.md` and run `scripts/generate_skills_150.py` + `scripts/generate_registries_and_docs.py`.
4. Dispatch execution via `engine/orchestration/skill_exec.py` so workflow DAGs, SQLite skill toggles, and `execution_logs` automatically track invocations.
