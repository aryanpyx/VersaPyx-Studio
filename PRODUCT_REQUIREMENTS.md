# Product Requirements Document — VersaPyx Studio v2.1

## 1. Product Vision
**VersaPyx Studio** is a local-first, hardware-aware desktop and browser software platform that unifies autonomous AI video production, a frame-accurate non-linear editor (NLE), automated short-clipping, multilingual voice synthesis, centralized workflow automation, and Antigravity IDE MCP control in a single cohesive application.

## 2. Target Users
- **Solo Technical Founders & Developers**: Generating launch films, SaaS UI promo videos (`Unslop`), and changelog reels locally without cloud subscriptions.
- **Event & Community Producers**: Turning raw unorganized multi-cam photos/videos into beat-synced aftermovies, highlights, and 60–120m documentaries.
- **Streamers & Content Repurposers**: Extracting viral 9:16 vertical Shorts/Reels with facecam splits, karaoke captions (`Framecap`), and multi-channel scheduling (`Postiz`).
- **AI-Assisted Editors (Antigravity Users)**: Automating complex multi-step pipelines through natural language or MCP tool calls directly synced to an editable visual timeline.

## 3. Core, Advanced & Automation Features

### Core Software Features
- **Single-Window Desktop Software & Unified Dev Server**: `VersaPyxStudio.exe` (EdgeWebView2 + embedded FastAPI `:8420` with zero terminal flash) and `npm run dev` (Vite HMR `:5173` auto-spawning `:8420`).
- **Unified SQLite Database (`data/versapyx.db`)**: Persistent storage for projects, timelines, assets, skill enablement/schemas, multi-step workflows, background job queue, execution logs, preferences, outputs, and approvals.
- **5-Track Visual NLE + Color + Audio Console**: Interactive timeline (`V1`, `V2`, `T1`, `A1/A2`), Razor (`C`), trim handles, persisted Tweakpane 3D VFX + timeline markers, real-pixel Waveform/RGB Parade/Vectorscope, 8 `.cube` 3D LUTs, EBU R128 mixer (`-14 / -16 LUFS`), and `.fcproj` interoperability.

### AI & Automation Features
- **Centralized 212-Skill & Workflow Engine**: Searchable catalog across Core (14), Specialized A–O (150), and External-Upstream (48) skills with per-skill enable/disable toggles, validation, sequential/parallel chaining, execution history, and security linting of untrusted `SKILL.md` files.
- **AI Orchestrator with Human-in-the-Loop Approvals**: Natural-language planner generating structured skill/agent plans, requesting clarification when source parameters are missing, and gating sensitive actions (`Postiz` live publishing, destructive deletes, voice-cloning consent).
- **Local-First Voice & Captions**: English/Hindi/Hinglish narration (`Chatterbox V3`, `Kokoro`, `Praxy`, `ZONOS3-Mini` textnorm/client, Windows SAPI), WhisperX alignment, and integrated `/framecap` SRT roundtrip studio.
- **Real YouTube/Video Clipper + Repurposer**: Actual `yt-dlp` highlight section download + `YuNet ONNX` split-facecam 9:16 rendering + `AutoClip` zero-LLM templates.

## 4. Primary User Workflows
1. **Autonomous Creation**: Choose preset/template -> inspect auto-budgeted skills -> optionally synthesize narration & pick Openverse CC music -> render via Remotion 4 / FFmpeg NVENC -> pass 6-Pass QA -> refine in Edit NLE.
2. **Live Clip & Social Delivery**: Probe/download URL with `yt-dlp` or load local recording -> generate split-facecam 9:16 Shorts or `AutoClip` cuts -> refine SRT captions in Framecap -> approve & export Postiz social bundle.
3. **Custom Workflow Automation**: Build multi-step skill workflows in the Studio Operations Workflow Builder -> run sequentially or in parallel -> monitor queue, CPU/GPU telemetry, and execution logs -> re-run or audit anytime.

## 5. Known Limitations & Future Scope
- **Local-First Model Constraints**: Full neural ZONOS3-Mini synthesis requires downloading ~9 GB model weights separately or connecting a ZONOS3 HTTP server; `piper`, `clipsai`, and `openshorts` require optional external binaries/containers not bundled offline.
- **Commercial Licensing Boundaries**: Remotion renders for organizations `>=4` staff require a Remotion Company License; `lemo-opuscar` NC docs/prompts and `openshorts/cloud/` commercial clauses must remain unbundled from proprietary SaaS distribution; `framecap`'s browser WASM video muxing loads `@ffmpeg/core` from CDN while SRT workflows operate fully offline.
- **Future Enhancements**: Native packaged WebGPU previewer shaders, distributed multi-worker render queue over Redis, and native Whisper large-v3 TensorRT acceleration on `>=8 GB` VRAM hardware.
