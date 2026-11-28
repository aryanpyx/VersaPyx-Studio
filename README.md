<div align="center">

<!-- Hero Animated SVG Header -->
<img src="./assets/readme/banner.svg" alt="VersaPyx Studio — Autonomous AI Video Editing, Motion Design & 3D VFX Engine" width="100%" />

<br/><br/>

<!-- Status & Tech Badges -->
[![Version](https://img.shields.io/badge/VersaPyx%20Studio-v2.0.0-a855f7?style=for-the-badge&logo=visualstudiocode&logoColor=white)](https://github.com/aryanpyx/VersaPyx-Studio)
[![AI Skills](https://img.shields.io/badge/AI%20Skills-205%20Registered-38bdf8?style=for-the-badge&logo=openai&logoColor=white)](./SKILL_REGISTRY.json)
[![Antigravity MCP](https://img.shields.io/badge/Antigravity%20MCP-16%20Live%20Tools-10b981?style=for-the-badge&logo=modelcontextprotocol&logoColor=white)](./.mcp.json)
[![Presets](https://img.shields.io/badge/Presets%20%26%20Styles-50%20Built--in-ff5e1a?style=for-the-badge&logo=ffmpeg&logoColor=white)](./presets/styles_30.json)
[![Render Engine](https://img.shields.io/badge/Remotion%204%20%2B%20Blender%205.3-Three.Quarks-34d399?style=for-the-badge&logo=blender&logoColor=white)](./compositions/Root.tsx)
[![Audio](https://img.shields.io/badge/EBU%20R128--14%20LUFS-Audio%20Master-fbbf24?style=for-the-badge&logo=audacity&logoColor=white)](./QUALITY_STANDARDS.md)
[![Hardware](https://img.shields.io/badge/GPU-NVENC%20%2B%20CUDA%2012.8-76b900?style=for-the-badge&logo=nvidia&logoColor=white)](./RENDER_CONFIG.json)

<br/>

**An autonomous, hardware-aware AI video editing, motion design, 3D VFX, voice synthesis, and multi-platform delivery studio.**  
*Scale seamlessly from 20-second viral 9:16 Reels & YouTube Shorts to 120-minute frame-accurate documentaries.*

<p>
  <a href="#-live-studio--rendered-showcases"><b>Visual Showcases</b></a> •
  <a href="#-antigravity-mcp--built-in-nle-editor"><b>Antigravity + NLE</b></a> •
  <a href="#-how-versapyx-studio-works"><b>Architecture</b></a> •
  <a href="#-205-skill-taxonomy"><b>205 AI Skills</b></a> •
  <a href="#-quick-start"><b>Quick Start</b></a> •
  <a href="#-cli--rest-api"><b>CLI & API</b></a> •
  <a href="#-quality--voice-standards"><b>Quality & Voice</b></a>
</p>

<!-- Real Blender 5.3 3D Studio Render -->
<img src="./assets/readme/blender-studio-3d.gif" alt="VersaPyx Studio 3D Metallic Orbital Emblem rendered in Blender 5.3 EEVEE Next" width="94%" />

</div>

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

<!-- Animated KPI Strip -->
<img src="./assets/readme/stats.svg" alt="VersaPyx Studio Telemetry: 205 AI Skills, 50 Presets & Styles, 16+ Local Voices, 254B Ticks/s, 6-Pass Automated QA" width="100%" />

<br/>

> [!TIP]
> **Every animated visual on this page was generated directly by VersaPyx Studio's own engines:**  
> **Blender 5.3** (`blender-studio-3d.gif`) • **Remotion 4 + Three.Quarks + React Postprocessing** (`remotion-motion-reel.gif`) • **Manim v0.22.1** (`manim-engine-viz.gif`) • **Playwright + React Studio UI** (`studio-ui-demo.gif`) • **Pure-Vector SMIL Diagrams** (`assets/readme/*.svg`).

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 🎬 Live Studio & Rendered Showcases

<table>
  <tr>
    <td width="50%" align="center">
      <h3>🖥️ Interactive React + Remotion Workspace</h3>
      <img src="./assets/readme/studio-ui-demo.gif" alt="VersaPyx Studio Live Interactive Web UI Walkthrough" width="100%" />
      <br/>
      <sub>Media Bin • Semantic Search • Prompt Director • Live Remotion Player • Before/After LUT Wipe • Tweakpane 3D VFX Inspector • Multi-Track Timeline</sub>
    </td>
    <td width="50%" align="center">
      <h3>✨ Remotion 4 + Three.Quarks Showreel</h3>
      <img src="./assets/readme/remotion-motion-reel.gif" alt="VersaPyx Studio Remotion 4, 3D LUT Wipe, 9:16 Shorts Facecam Engine & 6-Pass QA Showreel" width="100%" />
      <br/>
      <sub>Three.js Particle Shaders • 8x Deterministic <code>.cube</code> LUT Sweep • 9:16 Split-Facecam Shorts Engine • 6-Pass Automated Quality Gate</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <h3>📐 Exact Integer-Tick &amp; EBU R128 Physics</h3>
      <img src="./assets/readme/manim-engine-viz.gif" alt="Manim Visualization of 254,016,000,000 Ticks/sec Hierarchy & EBU R128 Audio Lock" width="100%" />
      <br/>
      <sub><b>254,016,000,000 ticks/sec</b> zero-drift long-form timing • Project → Acts → Chapters → Scenes → Frames • <b>-14.0 LUFS</b> audio mastering</sub>
    </td>
    <td width="50%" align="center">
      <h3>🎛️ Full Production Control Room</h3>
      <img src="./assets/readme/studio-screenshot.png" alt="VersaPyx Studio Full Workspace Control Room Screenshot" width="100%" />
      <br/>
      <sub>Real-time FastAPI WebSocket queue (<code>:8420</code>) + Vite React 19 UI (<code>:5173</code>) + GPU NVENC hardware telemetry + <code>.fcproj</code> desktop NLE bridge</sub>
    </td>
  </tr>
</table>

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 🤖 Antigravity MCP & Built-In NLE Editor

VersaPyx Studio combines **autonomous AI generation** with a **complete post-generation non-linear editor** (inspired by `filmcraft.exe`) and a live **Antigravity Model Context Protocol (MCP) server** (`.mcp.json`):

| Studio Workspace | Built-In Capabilities |
| :--- | :--- |
| **✨ AI Create Hub** | 8 ready workflows (SaaS Explainer, Hackathon Aftermovie, Documentary, 9:16 Reel, 3D Keynote, Educational Essay, Podcast Highlight, Beat Montage) + local English/Hindi/Hinglish voice synthesis + Openverse CC music search |
| **✂️ Shorts & Clip Lab** | YouTube Livestream → 9:16 Vertical Shorts extractor (YuNet corner facecam + karaoke captions) + Smart 16:9 ↔ 9:16 ↔ 1:1 Reframing + Conservative Restoration (`hqdn3d`, `deflicker`, `yadif`, Lanczos) |
| **🎬 Edit NLE** | **Edit right after full video generation or import any existing MP4** (auto scene-split) · Select (`V`) & **Razor (`C`)** split · Drag trim handles · **5-track timeline (`V1`, `V2`, `T1`, `A1/A2`)** · Rate Stretch (`0.25x–3x`) · Transform (`Scale`, `Rotate`, `Opacity`) · **Live Captions & Lower-Thirds editor** · **Undo / Redo** · **In-App AI Copilot Bar** |
| **🎨 Color & Scopes** | **Live Luma Waveform, RGB Parade & Vectorscope `<canvas>`** · 8 `.cube` 3D LUT Looks · Temperature, Tint, Exposure, Contrast, Highlights, Shadows, Saturation, Film Fade sliders · Before/After split wipe |
| **🎛️ Audio & Deliver** | A1/A2/A3 Track Console Mixer (`Gain`, `Mute`, `85Hz High-Pass`, `DeNoise`, Target `-14 / -16 / -23 LUFS`) · **6-Pass QA Gate breakdown** · Direct Export of **post-edit timelines** to MP4 NVENC / HEVC / WebM / GIF / PNG + `.fcproj` (`filmcraft.exe` launch) |
| **🔌 Antigravity MCP** | Included [`.mcp.json`](./.mcp.json) + [`engine/mcp_server.py`](./engine/mcp_server.py) exposes **16 live MCP tools** (`studio_status`, `generate_full_video`, `clip_youtube_shorts`, `import_video_to_nle`, `timeline_split_clip`, `timeline_trim_clip`, `timeline_update_clip`, `timeline_delete_clip`, `timeline_undo_redo`, `timeline_natural_edit`, `render_edited_video`, `run_skill`). Real-time `/ws/studio` WebSocket pushes Antigravity edits straight into the open Studio window. |

<br/>

## ⚡ End-to-End Autonomous Production Pipeline

<img src="./assets/readme/pipeline.svg" alt="5-Stage VersaPyx Autonomous Pipeline: Brief -> Media Intelligence -> Skill Orchestrator -> Multi-Engine Render -> 6-Pass QA" width="100%" />

<br/>

<img src="./assets/readme/features.svg" alt="Six Core Engine Capabilities: Video Editing, Motion Design, 3D & VFX, Audio Engine, Voice & Captions, Color Grading" width="100%" />

<br/>

## 🧠 How VersaPyx Studio Works

<img src="./assets/readme/architecture.svg" alt="VersaPyx Neural Orchestrator Architecture" width="100%" />

```mermaid
flowchart LR
    U["📝 Natural Language Brief\n+ Raw Clips / Images / URL"] --> MI["🔍 Media Intelligence Agent\nOpenCV · YuNet ONNX · WhisperX · dHash"]
    MI --> BR["🧠 Editorial Brain\n10-Factor Shot Ranking + Anti-Slop"]
    BR --> SR["🔀 Dynamic Skill Router\nSelects from 205 Skills & 50 Styles"]

    SR --> VE["✂️ Timeline Builder\n254B Ticks/s · J/L Cuts · Chapters"]
    SR --> VO["🎙️ Local AI Voice Engine\nKokoro · Chatterbox V3 · Piper · Indic"]
    SR --> AU["🔊 Audio Master\nLibrosa BPM · Sidechain Duck · -14 LUFS"]

    VE & VO & AU --> ENG{"🎨 Multi-Engine Renderer"}
    ENG -->|"Motion & UI"| REM["Remotion 4 + Three.Quarks\nGSAP · PixiJS · Lottie"]
    ENG -->|"3D & Volumetric"| BL["Blender 5.3 + Manim\nEffectCraft · LUT 3D"]
    ENG -->|"Encode & Mux"| FF["FFmpeg GPU NVENC\nh264 / hevc / libx264 fallback"]

    REM & BL & FF --> QA["✅ 6-Pass Quality Review\nFFprobe · blackdetect · Peak Repair"]
    QA -->|"Auto-Repair Loop"| FF
    QA --> OUT["📦 Delivery Master\n16:9 · 9:16 Shorts · 1:1 · SRT/VTT · .fcproj"]
```

<br/>

### What Makes VersaPyx Studio Different

| Capability | Traditional Editors | VersaPyx Studio |
| :--- | :--- | :--- |
| **Skill Orchestration** | Single hardcoded script | **205 modular skills** dynamically selected per brief & GPU profile (`engine/orchestration/skill_router.py`) |
| **Motion & 3D Stack** | Static CSS/FFmpeg text boxes | **Remotion 4 + Three.js + Three.Quarks + React Postprocessing + GSAP + PixiJS + Blender 5.3 + Manim + EffectCraft** |
| **Long-Form Reliability** | Floating-point drift & OOM crashes | **Exact integer tick math (`254,016,000,000` ticks/s)**, 960px proxies, normalized chapter chunks & **crash-safe checkpoint resume** |
| **Shorts & Stream Clipping** | Dumb center-crop cutting heads off | **`yt-dlp` sections + YuNet ONNX corner facecam split + neon seam + VTT word-level karaoke captions** (`engine/clipper/youtube_clipper.py`) |
| **Local-First Voice & Dubs** | Paid API lock-in | **Kokoro 82M, Chatterbox Multilingual V3 (Hindi/Hinglish/En), Piper, Sherpa-ONNX, Indic Parler-TTS, Windows SAPI** — `$0` API cost by default |
| **Quality Assurance** | Hope the export looks right | **Automated 6-Pass Review** (FFprobe, `blackdetect`, `freezedetect`, anti-slop rules, safe-zone audit, EBU R128 loudness & peak repair) |

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 📚 Complete Platform Matrix

<details open>
<summary><b>🧩 205-Skill Taxonomy — 14 Core + 150 Domain (A–O) + 41 Upstream, MCP &amp; Blender Skills</b></summary>
<br/>

| Tier / Code | Domain | Count | Highlights & Engine Bindings |
| :---: | :--- | :---: | :--- |
| **CORE** | **Studio Core Pipeline** | `14` | `master-director`, `media-analysis`, `video-editor`, `motion-design`, `cinematic-vfx`, `color-grading`, `audio-engine`, `caption-engine`, `storyboard`, `remotion`, `blender`, `ffmpeg`, `quality-assurance`, `final-export` |
| **A** | **Creative Direction & Storytelling** | `10` | Brief analysis, audience adaptation, multi-act narrative architecture, emotional arcs, reference style cloning, hook engineering |
| **B** | **Raw Footage Intelligence** | `10` | Shot detection (`PySceneDetect`), semantic search (`FAISS` / tags), YuNet/object detection, dHash dedupe, Laplacian blur, optical flow shake |
| **C** | **Professional Video Editing** | `10` | Rough/fine cut, exact tick trimming, match cuts, J/L cuts, audio cross-correlation multi-cam sync, B-roll placement, montage |
| **D** | **Long-Form & Documentary** | `10` | 30–120m Act/Chapter/Scene planning, transcript-based editing, topic segmentation, context memory, checkpointed chapter assembly |
| **E** | **Advanced Motion Graphics** | `10` | Kinetic typography (`snapSettle`), animated titles, safe lower thirds, logo stings, shape morphs, 2.5D parallax, Manim data viz |
| **F** | **Cinematic Camera & Movement** | `10` | Virtual dolly, 3D orbital camera, focal zoom, velocity editing, speed ramping, Farneback optical flow, stabilization |
| **G** | **VFX & Compositing** | `10` | Rotoscoping, chroma keying, planar tracking, screen replacement, depth parallax, Three.Quarks particles, bloom & light leaks |
| **H** | **Professional Colour Grading** | `10` | Rec.709 color space, white balance, shot matching, `~26°` skin-tone vector protection, 8 deterministic `.cube` 3D LUTs, 35mm film grain |
| **I** | **Image & Video Restoration** | `10` | Lanczos recovery, `hqdn3d` denoising, `deflicker`, `yadif` deinterlace, saliency 16:9 ↔ 9:16 ↔ 1:1 smart reframing |
| **J** | **Audio Engineering & Mastering** | `10` | `85 Hz` high-pass, `afftdn` noise attenuation, de-essing, transparent compression, sidechain ducking, `-14 / -16 LUFS` EBU R128 mastering |
| **K** | **AI Voice & Dubbing** | `10` | Local-first English / Hindi / Hinglish TTS, emotional pacing, pronunciation dictionaries, consent-gated voice cloning disclosure |
| **L** | **Music & Beat Sync** | `10` | Librosa BPM/onset beat grid snapping, stem separation, synthesized transition risers/whooshes/impacts, Openverse CC0/CC-BY license checks |
| **M** | **Captions & Accessibility** | `10` | WhisperX forced word alignment, karaoke kinetic captions, anonymous diarization (`Speaker 1/2`), safe-zone bounds, SRT/VTT/JSON exports |
| **N** | **Rendering & Infrastructure** | `10` | 960px H.264 proxies, bounded-RAM worker concurrency, CUDA/NVENC H.264/HEVC, `libx264` CPU fallback, MP4/WebM/GIF/PNG export |
| **O** | **Automation & Quality Assurance** | `10` | Autonomous director, dynamic skill router, self-critique auto-repair, budget estimator, `.fcproj` desktop NLE bundle packaging |
| **EXT** | **Upstream & Blender 5.3 Suite** | `40` | **28 Blender 5.3 skills** (`geometry-nodes`, `weather-fx`, `character-rigging`, etc.) + `reanimate`, `anidoodle`, `cinetic`, `motionmaxxing`, `huashu-art-motion`, `openshorts`, `clipsai`, `youtube-clipper`, `lxgic-clipper`, `remotion-best-practices` |

</details>

<details>
<summary><b>🎨 50 Editorial Presets & Style Profiles (20 Production Presets + 30 Signature Profiles)</b></summary>
<br/>

- **20 Production Presets** (`presets/presets.json`):  
  `hackathon-aftermovie` · `tech-event-recap` · `cinematic-event-highlights` · `instagram-reels` · `youtube-shorts` · `youtube-documentary` · `product-launch-film` · `website-explainer` · `saas-product-demo` · `corporate-promo` · `startup-pitch` · `fashion-ad` · `travel-cinematic` · `podcast-highlights` · `educational-explainer` · `animated-poster` · `logo-reveal` · `community-event-promo` · `interview-video` · `high-energy-music-montage`
- **30 Editorial Style Profiles** (`presets/styles_30.json`):  
  `cinematic-documentary` · `fast-paced-youtube` · `pro-educational-explainer` · `apple-product-presentation` · `modern-tech-launch` · `corporate-brand-film` · `netflix-docu-style` · `vox-editorial-explainer` · `minimalist-motion-graphics` · `high-energy-tech-aftermovie` · `startup-product-demo` · `luxury-fashion-commercial` · `film-travel-cinematic` · `music-driven-montage` · `podcast-highlight-reel` · `pro-interview-documentary` · `animated-storytelling` · `3d-product-presentation` · `sports-highlights` · `wedding-cinematics` · `short-film-trailer` · `historical-documentary` · `news-style-explainer` · `educational-course-video` · `animated-infographic-video` · `motivational-storytelling` · `real-estate-presentation` · `automotive-commercial` · `gaming-highlights` · `social-media-ad`

</details>

<details>
<summary><b>🎞️ 8 Deterministic <code>.cube</code> 3D LUT Color Grading Looks</b></summary>
<br/>

Located in `./assets/luts/` and applied with skin-tone vector protection (`Rec.709`):
`cinematic-teal-and-orange.cube` · `clean-commercial.cube` · `dark-luxury.cube` · `documentary.cube` · `high-contrast-event-recap.cube` · `modern-technology.cube` · `vintage.cube` · `warm-nostalgic-film.cube`

</details>

<details>
<summary><b>✂️ YouTube Livestream → 9:16 Vertical Shorts & Scheduling Toolkit</b></summary>
<br/>

Built inside `engine/clipper/youtube_clipper.py`, `compositions/GamingShortVertical.tsx`, and `scripts/`:
- **Smart Stream Slicing:** Downloads targeted 1080p60 highlight sections via `yt-dlp` without bloating disk with multi-hour full MP4s.
- **Corner Facecam Split:** Uses OpenCV **YuNet ONNX** + Haar cascade face detection to locate streamer webcams, cropping `facecam` (`1080x620`) over `gameplay` (`1080x1294`) separated by an animated neon seam divider.
- **Dual-Path Captions:** Parses YouTube progressive `<c>` `.vtt` word-level timestamps with cross-correlation offset alignment (or local **Faster-Whisper**) + Hinglish/English glossary normalization.
- **Automated Posting Helpers:** Ready-to-run staggered IST schedule scripts in `scripts/upload_youtube_shorts.py` and `scripts/upload_instagram_reels.py`.

</details>

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 🚀 Quick Start

### 1. Prerequisites & Setup

> [!IMPORTANT]
> Large model weights, Python `.venv/`, `node_modules/`, portable binaries (`tools/`), and raw media folders are excluded from Git tracking so this repository clones in seconds.

```powershell
# 1. Clone VersaPyx Studio
git clone https://github.com/aryanpyx/VersaPyx-Studio.git
cd VersaPyx-Studio

# 2. Install Python backend dependencies (Python 3.11+ recommended)
python -m venv .venv
.\.venv\Scripts\activate
pip install fastapi uvicorn pydantic numpy pillow soundfile opencv-python librosa openai-whisper faster-whisper manim yt-dlp ultralytics google-api-python-client google-auth-oauthlib instagrapi pytest

# 3. Install frontend & Remotion/Three.js motion stack (Node.js 20+)
npm install

# 4. Run hardware & tool diagnostics
.\versapyx.cmd doctor
```

<details>
<summary><b>⚙️ Optional Toolchains (FFmpeg NVENC, Blender 5.3, EffectCraft) & Hardware Modes</b></summary>

- **FFmpeg & FFprobe**: Ensure `ffmpeg` and `ffprobe` are on your `PATH` (or set `FFMPEG_PATH` / `FFPROBE_PATH`). Supports `h264_nvenc` / `hevc_nvenc` with automatic `libx264` CPU fallback.
- **Blender 5.3.0 & EffectCraft 0.25.1**: Place under `tools/blender/` and `tools/effectcraft/`, or set `BLENDER_BIN_PATH` / `EFFECTCRAFT_BIN_PATH`.
- **Adaptive Hardware Tiers** (`engine/hardware.py`):
  - `low-resource`: CPU/bounded concurrency (`1`), `libx264`, Piper/Windows SAPI fallback
  - `balanced`: `4 GB VRAM` (e.g. RTX 3050 Laptop), CUDA float16, Kokoro 82M / Chatterbox staged load, concurrency `2`, `960px` proxy generation
  - `high-performance`: `>= 8 GB VRAM`, concurrency up to `4`, Whisper `medium` tier

</details>

### 2. Launch VersaPyx Studio App (Desktop Window or Browser)

**One-Click Desktop App Mode** (builds `dist/`, starts unified FastAPI + WebSocket engine on `:8420`, and launches standalone window):

```powershell
.\versapyx-app.cmd
```

Or run development mode with live Vite HMR:

```powershell
# Terminal 1 — FastAPI Backend & WebSocket Render Queue (:8420)
.\.venv\Scripts\uvicorn.exe engine.server:app --host 127.0.0.1 --port 8420

# Terminal 2 — React 19 + Remotion 4 Studio UI (:5173)
npm run dev
```

To **connect Antigravity**, point your Antigravity MCP config to workspace [`.mcp.json`](./.mcp.json) (`python -m engine.mcp_server`) and click **Antigravity MCP** in the Studio header to monitor live tool sync.

---

## 💻 CLI & REST API

### CLI Quick Commands (`versapyx.cmd` / `filmcraft.cmd`)

```powershell
# Inspect CPU/GPU/CUDA/NVENC/FFmpeg/Blender readiness
.\versapyx.cmd doctor

# Non-destructive media scan & FAISS/tag semantic index
.\versapyx.cmd ingest --input .\inputs
.\versapyx.cmd search "coding builders stage"

# End-to-end autonomous production from prompt + raw media
.\versapyx.cmd auto --input .\inputs --prompt "Create a 45-second tech launch film with kinetic typography and beat-synced cuts" --duration 45s --resolution 1080p

# Local multilingual AI voice synthesis (English / Hindi / Hinglish)
.\versapyx.cmd voice --script "Welcome to VersaPyx Studio." --language en --preset tech-explainer

# Smart saliency-tracked social repurposing (9:16 Reels / Shorts / 1:1 Square)
.\versapyx.cmd repurpose --input .\outputs\master.mp4 --format reels

# Checkpoint resume for interrupted 60-120 minute long-form renders
.\versapyx.cmd resume --project my_longform_doc

# Direct execution of any of the 205 registered skills
.\versapyx.cmd skill filmcraft-resource-budgeting --params "{\"duration_sec\": 3600, \"resolution\": \"1080p\"}"
```

<details>
<summary><b>🌐 FastAPI &amp; WebSocket Endpoints (<code>engine/server.py</code>)</b></summary>

| Method &amp; Path | Purpose |
| :--- | :--- |
| `GET /api/health` | Live hardware profile, GPU/VRAM, NVENC flags & engine version |
| `GET /api/presets` | Returns all 20 base presets, 30 style profiles & 8 color LUT specs |
| `GET /api/skills` &amp; `POST /api/skills/{skill_id}/run` | Lists all 205 skills or invokes any skill synchronously |
| `GET /api/media` &amp; `GET /api/search?q=...` | Scans & groups workspace media; runs semantic index search |
| `POST /api/upload` &amp; `POST /api/plan` | Uploads raw assets & generates instant storyboard + skill/budget estimate |
| `POST /api/voice/synthesize` | Synthesizes chunked `-16 LUFS` narration via local TTS catalog |
| `POST /api/render` &amp; `WS /ws/jobs/{job_id}` | Queues autonomous video renders & streams live percentage progress |
| `GET /api/projects/{id}/review` &amp; `POST /api/repurpose` | Inspects 6-pass QA diagnostics or smart-reframes exports to 9:16 / 1:1 |

</details>

<br/>

## 🛡️ Quality & Voice Standards

<details>
<summary><b>✅ 6-Pass Automated Review &amp; Audio/Voice Governance (<code>QUALITY_STANDARDS.md</code> / <code>VOICE_MODEL_GUIDE.md</code>)</b></summary>

1. **Technical Editor**: FFprobe container/stream parity, target dimensions & FPS, `blackdetect` / `freezedetect`.
2. **Senior Creative Editor**: `AutonomousEditorialBrain` anti-slop guardrails (diverse camera motion, shot variety, beat motivation, no fabricated quotes/winners).
3. **Motion Graphics Designer**: Safe-zone enforcement (`>= 6%` landscape, `>= 10%` 9:16 vertical) & title overflow bounds.
4. **Professional Colourist**: Rec.709 delivery normalization, `.cube` 3D LUT consistency, skin-tone hue preservation.
5. **Sound Engineer**: `-14 LUFS` social / `-16 LUFS` documentary normalization, true peak `<= -1.5 dBTP` (auto-repaired if `> -0.2 dBFS`), sidechain ducking.
6. **Final Production Supervisor**: Duration tolerance, WhisperX caption timing alignment, CC0 / PDM / CC-BY Openverse commercial license tracking.

> **Local-First Voice & Cloning Ethics**: VersaPyx Studio cleanly separates code licenses from model-weight licenses (`VOICE_MODEL_GUIDE.md`), blocks reference-voice cloning unless `consent_verified=True` is explicitly recorded, and never hits paid cloud APIs without user credentials and consent.

</details>

<br/>

## 📁 Repository Architecture

```text
VersaPyx-Studio/
├── .agents/skills/        # 205 modular skill definitions (SKILL.md + triggers + Antigravity MCP)
├── .mcp.json              # Antigravity Studio MCP server bridge config (16 live NLE tools)
├── agents/                # 10 autonomous domain agents (director, editor, vfx, qa...)
├── assets/
│   ├── luts/              # 8 deterministic Rec.709 .cube 3D LUT files
│   ├── sfx/               # Synthesized impact, riser, and whoosh transitions
│   └── readme/            # Multi-engine animated SVG, Blender 3D, Remotion & Manim showcases
├── compositions/          # Remotion 4 + Three.Quarks + React Three Fiber video timelines
├── engine/
│   ├── clipper/           # YouTube livestream 9:16 vertical split-facecam & VTT caption engine
│   ├── desktop_app.py     # Standalone desktop NLE launcher (FastAPI :8420 + App window)
│   ├── editorial/         # 10-factor Editorial Brain & anti-slop guardrails
│   ├── mcp_server.py      # Two-way Antigravity stdio MCP server + live WebSocket UI sync
│   ├── media-intelligence/# Device metadata, multi-cam audio sync, FAISS/semantic index
│   ├── orchestration/     # Dynamic 205-skill router, executor & 10 autonomous modes
│   ├── quality/           # 6-pass automated technical & creative quality review
│   ├── timeline/          # NLE editor (editor.py) + 254B tick/s longform checkpoint engine
│   └── voice/             # Local-first EN/HI/Hinglish voice catalog & chunked synthesis
├── integrations/py/       # FFmpeg NVENC, Blender 5.3, Manim, EffectCraft, Openverse, .fcproj bridge
├── presets/               # 20 production presets + 30 editorial style profiles
├── scripts/               # Batch builders, registry generators & social upload schedulers
├── studio/src/            # 5-Workspace React 19 + Remotion 4 Studio UI (Create, Clipper, Edit, Color, Deliver)
├── tests/                 # Pytest end-to-end, MCP & NLE roundtrip suite + Node Playwright checks
├── versapyx-app.cmd       # One-click desktop app launcher
├── versapyx.cmd           # Primary CLI entrypoint (with filmcraft.cmd alias)
└── SKILL_REGISTRY.json    # Live registry of all 205 capabilities
```

<br/>

## 🧪 Running Verification Tests

```powershell
# TypeScript & Vite Production Build
npm run typecheck
npm run build

# Node.js Multi-Engine Smoke Tests (Three.js, Three.Quarks, GSAP, PixiJS, Tweakpane, Playwright)
npm run test:node

# Python End-to-End Pipeline, NLE & Antigravity MCP Tests
.\.venv\Scripts\python.exe -m pytest tests\test_studio_nle_mcp.py tests\test_filmcraft2_suite.py -k "mcp or import_split or skills or multicam"
```

<br/>

<!-- Tech Stack Continuous Marquee -->
<img src="./assets/readme/techscroll.svg" alt="VersaPyx Studio Technology Stack" width="100%" />

<br/>

<!-- Animated Signature Footer -->
<img src="./assets/readme/footer.svg" alt="VersaPyx Studio — Built by Aryan Pandey" width="100%" />
