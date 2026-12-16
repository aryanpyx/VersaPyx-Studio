<div align="center">

<!-- Hero Animated SVG Header -->
<img src="./assets/readme/banner.svg" alt="VersaPyx Studio — Autonomous AI Video Editing, Motion Design & 3D VFX Engine" width="100%" />

<br/><br/>

<!-- Status & Tech Badges -->
[![Version](https://img.shields.io/badge/VersaPyx%20Studio-v2.0.0-18181b?style=for-the-badge&logo=visualstudiocode&logoColor=white)](https://github.com/aryanpyx/VersaPyx-Studio)
[![Desktop App](https://img.shields.io/badge/Windows%20App-EdgeWebView2%20EXE-2563eb?style=for-the-badge&logo=windows&logoColor=white)](./desktop_launcher/VersaPyxStudio.cs)
[![AI Skills](https://img.shields.io/badge/AI%20Skills-212%20Registered-38bdf8?style=for-the-badge&logo=openai&logoColor=white)](./SKILL_REGISTRY.json)
[![Antigravity MCP](https://img.shields.io/badge/Antigravity%20MCP-21%20Live%20Tools-10b981?style=for-the-badge&logo=modelcontextprotocol&logoColor=white)](./.mcp.json)
[![Presets](https://img.shields.io/badge/Presets%20%26%20Styles-50%20Built--in-ff5e1a?style=for-the-badge&logo=ffmpeg&logoColor=white)](./presets/styles_30.json)
[![Render Engine](https://img.shields.io/badge/Remotion%204%20%2B%20Blender%205.3-Three.Quarks-34d399?style=for-the-badge&logo=blender&logoColor=white)](./compositions/Root.tsx)
[![Audio](https://img.shields.io/badge/EBU%20R128--14%20LUFS-Audio%20Master-fbbf24?style=for-the-badge&logo=audacity&logoColor=white)](./QUALITY_STANDARDS.md)
[![Hardware](https://img.shields.io/badge/GPU-NVENC%20%2B%20CUDA%2012.8-76b900?style=for-the-badge&logo=nvidia&logoColor=white)](./RENDER_CONFIG.json)

<br/>

**A complete native Windows desktop NLE software, multi-engine AI video creation studio, and live Antigravity MCP workstation.**  
*Scale seamlessly from 20-second viral 9:16 Reels & YouTube Shorts to 120-minute frame-accurate documentaries.*

<p>
  <a href="#-desktop-software--live-antigravity-control"><b>Desktop App + Antigravity</b></a> •
  <a href="#-live-studio--rendered-showcases"><b>Visual Showcases</b></a> •
  <a href="#-integrated-ecosystems"><b>Integrated Tools</b></a> •
  <a href="#-how-versapyx-studio-works"><b>Architecture</b></a> •
  <a href="#-complete-platform-matrix"><b>212 AI Skills</b></a> •
  <a href="#-quick-start"><b>Quick Start</b></a> •
  <a href="#-cli--rest-api"><b>CLI & API</b></a>
</p>

<!-- Real Blender 5.3 3D Studio Render -->
<img src="./assets/readme/blender-studio-3d.gif" alt="VersaPyx Studio 3D Metallic Orbital Emblem rendered in Blender 5.3 EEVEE Next" width="94%" />

</div>

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

<!-- Animated KPI Strip -->
<img src="./assets/readme/stats.svg" alt="VersaPyx Studio Telemetry: 212 AI Skills, 50 Presets & Styles, 16+ Local Voices, 254B Ticks/s, 6-Pass Automated QA" width="100%" />

<br/>

> [!TIP]
> **Every animated visual and screenshot on this page comes straight from VersaPyx Studio's own engines:**  
> **EdgeWebView2 Studio UI & Antigravity Control Center** (`studio-screenshot.png`, `antigravity-mcp.png`) • **Blender 5.3** (`blender-studio-3d.gif`) • **Remotion 4 + Three.Quarks + React Postprocessing** (`remotion-motion-reel.gif`) • **Manim v0.22.1** (`manim-engine-viz.gif`) • **Pure-Vector SMIL Diagrams** (`assets/readme/*.svg`).

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 🖥️ Desktop Software & Live Antigravity Control

VersaPyx Studio ships as a standalone **Windows desktop application** (`VersaPyxStudio.exe` + Inno Setup installer `VersaPyxStudio-LauncherSetup.exe`) backed by an embedded FastAPI/WebSocket server (`:8420`), **SQLite WAL persistence (`data/versapyx.db`)**, **Windows DPAPI secret encryption**, a **6-workspace Dark & Light React NLE**, a **DAG Workflow Engine & AI Orchestrator**, and a real-time **Antigravity MCP Control Center** ([`.mcp.json`](./.mcp.json)).

<table>
  <tr>
    <td width="50%" align="center">
      <h3>🎛️ Native Desktop NLE Studio</h3>
      <img src="./assets/readme/studio-screenshot.png" alt="VersaPyx Studio Unslop Graphite 5-Workspace NLE Interface" width="100%" />
      <br/>
      <sub>Embedded EdgeWebView2 window • 5 Workspaces (AI Create, Shorts & Clip, Edit NLE, Color & Scopes, Audio & Deliver) • Topbar Skills (212) + Antigravity MCP</sub>
    </td>
    <td width="50%" align="center">
      <h3>🔌 Antigravity IDE & Software Control Center</h3>
      <img src="./assets/readme/antigravity-mcp.png" alt="Antigravity MCP Live Self-Test, 19 Tools & 212 Skills Control Center" width="100%" />
      <br/>
      <sub>3-Tab Control Center: Live MCP Handshake Self-Test (<code>19 Tools</code>) • Agent Copilot & Timeline Macros • Interactive Browser across all <code>212</code> Skills</sub>
    </td>
  </tr>
</table>

| Layer | Built-In Capabilities |
| :--- | :--- |
| **🖥️ Windows Desktop Shell** | [`engine/desktop_app.py`](./engine/desktop_app.py) + [`desktop_launcher/VersaPyxStudio.cs`](./desktop_launcher/VersaPyxStudio.cs) + [`installer/VersaPyxStudio.iss`](./installer/VersaPyxStudio.iss) (`versapyx.ico`). Boots embedded Uvicorn `:8420` inside **EdgeWebView2 (`pywebview`)** with zero terminal flash, automatic server teardown on close, and `--browser` / `--check` CLI flags. |
| **✨ AI Create Hub** | 8 ready workflows (SaaS Explainer, Hackathon Aftermovie, Documentary, 9:16 Reel, 3D Keynote, Educational Essay, Podcast Highlight, Beat Montage) + local **ZONOS3-Mini / Kokoro / Chatterbox / Piper / Indic** voice synthesis + **Unslop** before/after site promos + **Lemo-Opuscar** styles + Openverse CC audio search. |
| **✂️ Shorts & Clip Lab** | **yt-dlp** URL probing, heatmaps, subtitles & selective downloads · **AutoClip** highlight generation (`cinema`, `editorial`, `news`, `street`) · **YouTube Livestream → 9:16 Vertical Shorts** (`YuNet` facecam split + karaoke captions) · Smart 16:9 ↔ 9:16 ↔ 1:1 Reframing · Conservative Restoration (`hqdn3d`, `deflicker`, `yadif`). |
| **🎬 Edit NLE & Framecap** | Edit right after full generation or import any existing MP4 · Select (`V`) & **Razor (`C`)** split · Drag trim handles · **5-track timeline (`V1`, `V2`, `T1`, `A1/A2`)** · Rate Stretch (`0.25x–3x`) · Transform (`Scale`, `Rotate`, `Opacity`) · **Framecap Caption Studio** (`/framecap` SRT roundtrip) · **Undo / Redo** · **In-App AI Copilot Bar**. |
| **🎨 Color & Scopes** | **Live Luma Waveform, RGB Parade & Vectorscope `<canvas>`** · 8 `.cube` 3D LUT Looks · Temperature, Tint, Exposure, Contrast, Highlights, Shadows, Saturation, Film Fade sliders · Before/After split wipe. |
| **🎛️ Audio, Deliver & Postiz** | A1/A2/A3 Track Console Mixer (`Gain`, `Mute`, `85Hz High-Pass`, `DeNoise`, `-14 / -16 / -23 LUFS`) · **6-Pass QA Gate** · Export to MP4 NVENC / HEVC / WebM / GIF / PNG + `.fcproj` (`filmcraft.exe`) · **Postiz Multi-Platform Publisher** (YouTube, Instagram, TikTok, X, LinkedIn, Threads, Bluesky). |
| **⚙️ Studio Ops, Workflows & Security** | **Unified SQLite WAL Store (`data/versapyx.db`)** · **Sequential/Parallel DAG Workflow Builder** · **AI Instruction Orchestrator** (clarification & approval gates) · **Enable/Disable Controls across all 212 Skills** · **Worker Queue & Hardware Monitor** · **Windows DPAPI Secrets & SSFR/Traversal Guards**. |
| **🤖 Antigravity MCP (`21 Tools`)** | [`.mcp.json`](./.mcp.json) + [`engine/mcp_server.py`](./engine/mcp_server.py) exposes **21 live MCP tools** (`studio_status`, `list_projects_and_media`, `list_presets_and_skills`, `run_skill`, `run_saved_workflow`, `run_ai_orchestration`, `generate_full_video`, `clip_youtube_shorts`, `ytdlp_media_tool`, `autoclip_video_tool`, `postiz_social_publish`, `import_video_to_nle`, `timeline_inspect`, `timeline_split_clip`, `timeline_trim_clip`, `timeline_update_clip`, `timeline_add_clip`, `timeline_delete_clip`, `timeline_natural_edit`, `timeline_undo_redo`, `render_edited_video`) synced over `/ws/studio` + verified by `POST /api/antigravity/test-mcp`. |

<br/>

## 🎬 Live Studio & Rendered Showcases

<table>
  <tr>
    <td width="50%" align="center">
      <h3>🖥️ Interactive Workspace Flow</h3>
      <img src="./assets/readme/studio-ui-demo.gif" alt="VersaPyx Studio Interactive Web UI Walkthrough" width="100%" />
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
      <h3>🎨 Deterministic Multi-Engine VFX &amp; Color</h3>
      <img src="./assets/readme/features.svg" alt="Six Core Engine Capabilities: Video Editing, Motion Design, 3D & VFX, Audio Engine, Voice & Captions, Color Grading" width="100%" />
      <br/>
      <sub>Hardware-aware routing across Remotion 4, Blender 5.3 EEVEE Next, Manim 0.22, EffectCraft, WhisperX, Librosa &amp; NVENC</sub>
    </td>
  </tr>
</table>

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 🔗 Integrated Ecosystems

VersaPyx Studio integrates modular open-source tools behind typed Python bridges (`integrations/py/`), registered skills (`.agents/skills/`), REST endpoints (`engine/server.py`), and Antigravity MCP tools:

| Integration | Bridge & Skill | Capabilities Inside Studio |
| :--- | :--- | :--- |
| **🎙️ Zyphra ZONOS3-Mini** | [`zonos3_client.py`](./integrations/py/zonos3_client.py) · [`.agents/skills/zonos3-mini`](./.agents/skills/zonos3-mini/SKILL.md) | 44-language neural TTS, isolated Python 3.12 runtime, Rust text normalization, speech-edit infill, and consent-gated zero-shot voice cloning fallback. |
| **🎞️ Lemo-Opuscar** | [`lemo_opuscar.py`](./integrations/py/lemo_opuscar.py) · [`.agents/skills/lemo-opuscar`](./.agents/skills/lemo-opuscar/SKILL.md) | 100 curated editorial motion-design styles & automated still/animation rendering via Playwright Chromium. |
| **🧼 Unslop (`@heydamir`)** | [`unslop_bridge.py`](./integrations/py/unslop_bridge.py) · [`.agents/skills/unslop`](./.agents/skills/unslop/SKILL.md) | Live DOM/visual quality audits (`POST /api/unslop/audit`), Playwright UI snapshots (`/api/unslop/snapshot`), SaaS before/after promo story generation (`/api/unslop/story`), and clean graphite UI tokens in `studio/`. |
| **💬 Framecap Studio** | [`framecap_bridge.py`](./integrations/py/framecap_bridge.py) · [`.agents/skills/framecap`](./.agents/skills/framecap/SKILL.md) | Interactive browser SRT & caption timeline editor mounted at `/framecap`, with two-way project SRT export/import sync (`/api/framecap/*`). |
| **📥 yt-dlp** | [`ytdlp_bridge.py`](./integrations/py/ytdlp_bridge.py) · [`.agents/skills/yt-dlp`](./.agents/skills/yt-dlp/SKILL.md) | Probe metadata/chapters/heatmaps/subtitles and selectively fetch video/audio segments (`POST /api/ytdlp/*` & `ytdlp_media_tool` MCP). |
| **✂️ AutoClip** | [`autoclip_bridge.py`](./integrations/py/autoclip_bridge.py) · [`.agents/skills/autoclip`](./.agents/skills/autoclip/SKILL.md) | Topic segmentation and highlight clip prep/render with `cinema`, `editorial`, `news`, `street` templates (`POST /api/autoclip/*` & `autoclip_video_tool` MCP). |
| **📣 Postiz (`postiz-app`)** | [`postiz_bridge.py`](./integrations/py/postiz_bridge.py) · [`.agents/skills/postiz`](./.agents/skills/postiz/SKILL.md) | Multi-platform post drafts & scheduled publishing to YouTube, Instagram, TikTok, X, LinkedIn, Threads & Bluesky (`GET/POST /api/postiz/*` & `postiz_social_publish` MCP). |

<br/>

## ⚡ End-to-End Autonomous Production Pipeline

<img src="./assets/readme/pipeline.svg" alt="5-Stage VersaPyx Autonomous Pipeline: Brief -> Media Intelligence -> Skill Orchestrator -> Multi-Engine Render -> 6-Pass QA" width="100%" />

<br/>

## 🧠 How VersaPyx Studio Works

<img src="./assets/readme/architecture.svg" alt="VersaPyx Neural Orchestrator Architecture" width="100%" />

```mermaid
flowchart LR
    U["📝 Natural Language Brief / Antigravity MCP\n+ Raw Clips / Images / URL"] --> MI["🔍 Media Intelligence Agent\nOpenCV · YuNet ONNX · WhisperX · yt-dlp"]
    MI --> BR["🧠 Editorial Brain\n10-Factor Shot Ranking + Anti-Slop"]
    BR --> SR["🔀 Dynamic Skill Router\nSelects from 212 Skills & 50 Styles"]

    SR --> VE["✂️ Timeline Builder\n254B Ticks/s · AutoClip · NLE Cuts"]
    SR --> VO["🎙️ Local AI Voice Engine\nZONOS3 · Kokoro · Chatterbox · Piper"]
    SR --> AU["🔊 Audio Master\nLibrosa BPM · Sidechain Duck · -14 LUFS"]

    VE & VO & AU --> ENG{"🎨 Multi-Engine Renderer"}
    ENG -->|"Motion & UI"| REM["Remotion 4 + Three.Quarks\nUnslop · Lemo · GSAP · PixiJS"]
    ENG -->|"3D & Volumetric"| BL["Blender 5.3 + Manim\nEffectCraft · LUT 3D"]
    ENG -->|"Encode & Mux"| FF["FFmpeg GPU NVENC\nh264 / hevc / libx264 fallback"]

    REM & BL & FF --> QA["✅ 6-Pass Quality Review\nFFprobe · blackdetect · Peak Repair"]
    QA -->|"Auto-Repair Loop"| FF
    QA --> OUT["📦 Desktop Preview & Delivery\n16:9 · 9:16 Shorts · Framecap SRT · Postiz · .fcproj"]
```

<br/>

### What Makes VersaPyx Studio Different

| Capability | Traditional Editors | VersaPyx Studio |
| :--- | :--- | :--- |
| **Desktop Software + Antigravity Sync** | Siloed web scripts or closed proprietary GUIs | **Native Windows `.exe` (`pywebview` EdgeWebView2)** + **19 live Antigravity MCP tools** pushing edits directly into the open NLE over WebSockets |
| **Skill Orchestration** | Single hardcoded script | **212 modular skills** dynamically selected per brief & GPU profile (`engine/orchestration/skill_router.py`) |
| **Motion, UI Promo & 3D Stack** | Static CSS/FFmpeg text boxes | **Remotion 4 + Three.js + Three.Quarks + Unslop + Lemo-Opuscar + GSAP + PixiJS + Blender 5.3 + Manim + EffectCraft** |
| **Long-Form Reliability** | Floating-point drift & OOM crashes | **Exact integer tick math (`254,016,000,000` ticks/s)**, 960px proxies, normalized chapter chunks & **crash-safe checkpoint resume** |
| **Shorts & Stream Clipping** | Dumb center-crop cutting heads off | **`yt-dlp` sections + AutoClip highlights + YuNet ONNX corner facecam split + VTT/SRT karaoke captions + Postiz publishing** |
| **Local-First Voice & Dubs** | Paid API lock-in | **ZONOS3-Mini (44 languages), Kokoro 82M, Chatterbox Multilingual V3 (Hindi/Hinglish/En), Piper, Sherpa-ONNX, Windows SAPI** — `$0` API cost by default |
| **Quality Assurance** | Hope the export looks right | **Automated 6-Pass Review** (FFprobe, `blackdetect`, `freezedetect`, anti-slop rules, safe-zone audit, EBU R128 loudness & peak repair) |

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 📚 Complete Platform Matrix

<details open>
<summary><b>🧩 212-Skill Taxonomy — 14 Core + 150 Domain (A–O) + 48 Upstream, MCP &amp; Blender Skills</b></summary>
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
| **EXT** | **Upstream, MCP & Blender 5.3 Suite** | `48` | **28 Blender 5.3 skills** + `zonos3-mini`, `lemo-opuscar`, `unslop`, `framecap`, `yt-dlp`, `autoclip`, `postiz`, `versapyx-mcp-bridge`, `reanimate`, `anidoodle`, `cinetic`, `motionmaxxing`, `huashu-art-motion`, `openshorts`, `clipsai`, `youtube-clipper`, `lxgic-clipper`, `remotion-best-practices` |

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
<summary><b>✂️ YouTube Livestream → 9:16 Vertical Shorts & Postiz Scheduling Toolkit</b></summary>
<br/>

Built inside `engine/clipper/youtube_clipper.py`, `integrations/py/ytdlp_bridge.py`, `autoclip_bridge.py`, `postiz_bridge.py`, and `compositions/GamingShortVertical.tsx`:
- **Smart Stream Slicing:** Downloads targeted 1080p60 highlight sections via `yt-dlp` without bloating disk with multi-hour full MP4s.
- **Corner Facecam Split:** Uses OpenCV **YuNet ONNX** + Haar cascade face detection to locate streamer webcams, cropping `facecam` (`1080x620`) over `gameplay` (`1080x1294`) separated by an animated neon seam divider.
- **Dual-Path Captions + Framecap:** Parses YouTube progressive `<c>` `.vtt` word-level timestamps with cross-correlation offset alignment (or local **Faster-Whisper**) and syncs cleanly with `/framecap` SRT timeline editing.
- **Social Publishing:** Built-in Postiz API client + `scripts/upload_youtube_shorts.py` and `scripts/upload_instagram_reels.py`.

</details>

<br/>
<img src="./assets/readme/divider.svg" alt="" width="100%" />
<br/>

## 🚀 Quick Start

### 1. Prerequisites & Setup

> [!IMPORTANT]
> Large model weights, compiled `.exe` installers, Python `.venv/`, `node_modules/`, portable binaries (`tools/`), cloned upstream repos (`integrations/repos/`), and raw media folders are excluded from Git tracking so this repository clones in seconds.

```powershell
# 1. Clone VersaPyx Studio
git clone https://github.com/aryanpyx/VersaPyx-Studio.git
cd VersaPyx-Studio

# 2. Install Python backend & EdgeWebView2 desktop dependencies (Python 3.11+ recommended)
python -m venv .venv
.\.venv\Scripts\activate
pip install fastapi uvicorn pydantic numpy pillow soundfile opencv-python librosa openai-whisper faster-whisper manim yt-dlp ultralytics pywebview google-api-python-client google-auth-oauthlib instagrapi pytest

# 3. Install frontend & Remotion/Three.js motion stack (Node.js 20+)
npm install
npm run build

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

### 2. Build & Launch Native Desktop App (or Dev Mode)

**Build the native Windows GUI `.exe` & setup installer (optional after `npm run build`):**

```powershell
# Verify Python WebView2 + frontend dist readiness
.\.venv\Scripts\python.exe -m engine.desktop_app --check

# Compile native zero-console VersaPyxStudio.exe (Windows .NET Framework C# compiler)
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /target:winexe /win32icon:assets\brand\versapyx.ico /out:VersaPyxStudio.exe desktop_launcher\VersaPyxStudio.cs

# Optional: Build Windows installer via Inno Setup 6 (outputs/installer/VersaPyxStudio-LauncherSetup.exe)
ISCC.exe installer\VersaPyxStudio.iss
```

**One-Click Launch** (launches `VersaPyxStudio.exe` EdgeWebView2 app or `pythonw -m engine.desktop_app`):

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

To **connect Antigravity**, point your Antigravity MCP config to workspace [`.mcp.json`](./.mcp.json) (`python -m engine.mcp_server`), then open **Antigravity MCP** in the Studio top bar and click **Run Live MCP Self-Test** to verify all `19` tools and `/ws/studio` live sync.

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

# Direct execution of any of the 212 registered skills
.\versapyx.cmd skill filmcraft-resource-budgeting --params "{\"duration_sec\": 3600, \"resolution\": \"1080p\"}"
```

<details>
<summary><b>🌐 FastAPI &amp; WebSocket Endpoints (<code>engine/server.py</code>)</b></summary>

| Method &amp; Path | Purpose |
| :--- | :--- |
| `GET /api/health` &amp; `GET /api/system/capabilities` | Live hardware profile, GPU/VRAM, NVENC flags, tool registry & desktop software readiness |
| `GET /api/antigravity/status` &amp; `POST /api/antigravity/test-mcp` | Live `.mcp.json` config, connected WebSocket count & live 21-tool MCP handshake self-test |
| `GET /api/presets`, `GET /api/skills`, `POST /api/skills/{id}/toggle` &amp; `/run` | Lists 50 presets/styles, merges SQLite enablement & schemas across all 212 skills, toggles or executes skills |
| `GET/POST/DELETE /api/workflows*`, `POST /api/workflows/{id}/run` &amp; `/api/orchestrate` | CRUD + sequential/parallel DAG execution, AI orchestration planning, clarification & approval gates |
| `GET /api/metrics`, `GET /api/logs`, `GET/POST /api/settings`, `GET/POST /api/approvals*` | Live hardware metrics, SQLite audit logs, DPAPI-encrypted settings & operator approval queue |
| `GET /api/media`, `GET /api/search?q=...` &amp; `POST /api/upload` | Scans & groups workspace media, semantic search, and raw asset upload |
| `POST /api/plan`, `POST /api/render` &amp; `WS /ws/jobs/{job_id}` | Storyboard/budget planning, async render queuing & real-time progress streaming |
| `POST /api/timeline/*` &amp; `WS /ws/studio` | Full post-gen NLE operations (import, split, trim, clip add/delete, undo/redo, AI copilot, render) synced with Antigravity |
| `POST /api/ytdlp/*`, `POST /api/autoclip/*`, `POST /api/unslop/*` | URL probing/downloads, AI clip templates, UI quality audits & SaaS story video generation |
| `GET /framecap`, `/api/framecap/*` &amp; `/api/postiz/*` | Interactive browser SRT studio sync and multi-platform Postiz social scheduling/publishing |
| `POST /api/voice/synthesize`, `GET /api/projects/{id}/review`, `POST /api/repurpose` | Chunked local narration, 6-pass QA inspection & 9:16 / 1:1 saliency reframing |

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
├── .agents/skills/        # 212 modular skill definitions (SKILL.md + Antigravity MCP bridges)
├── .mcp.json              # Antigravity Studio MCP bridge config (19 live NLE/automation tools)
├── agents/                # 10 autonomous domain agents (director, editor, vfx, qa...)
├── assets/
│   ├── brand/             # Custom multi-res desktop app icon (versapyx.ico / versapyx_256.png)
│   ├── luts/              # 8 deterministic Rec.709 .cube 3D LUT files
│   ├── sfx/               # Synthesized impact, riser, and whoosh transitions
│   └── readme/            # Studio captures, Antigravity Control Center, SVG, Blender 3D, Remotion & Manim visuals
├── compositions/          # Remotion 4 + Three.Quarks + React Three Fiber video timelines
├── desktop_launcher/      # Native Win32 GUI C# launcher source (VersaPyxStudio.cs -> VersaPyxStudio.exe)
├── engine/
│   ├── db/                # Thread-safe SQLite WAL database (`data/versapyx.db`) & legacy migration
│   ├── security.py        # Path containment, SSRF URL filter, Windows DPAPI secret storage & doc audit
│   ├── clipper/           # YouTube livestream 9:16 vertical split-facecam & VTT caption engine
│   ├── desktop_app.py     # Embedded FastAPI :8420 + pywebview EdgeWebView2 desktop host
│   ├── editorial/         # 10-factor Editorial Brain & anti-slop guardrails
│   ├── mcp_server.py      # Two-way Antigravity stdio MCP server (21 tools) + live WebSocket UI sync
│   ├── media-intelligence/# Device metadata, multi-cam audio sync, FAISS/semantic index
│   ├── orchestration/     # Dynamic 212-skill router, metadata schemas, DAG workflow engine & AI orchestrator
│   ├── quality/           # 6-pass automated technical & creative quality review
│   ├── timeline/          # NLE editor (editor.py) + 254B tick/s longform checkpoint engine
│   └── voice/             # Local-first ZONOS3 / Kokoro / Chatterbox / Piper EN/HI/Hinglish voice catalog
├── installer/             # Inno Setup 6 Windows installer script (VersaPyxStudio.iss)
├── integrations/py/       # FFmpeg, Blender 5.3, Manim, EffectCraft, ZONOS3, Lemo, Unslop, Framecap, yt-dlp, AutoClip, Postiz
├── presets/               # 20 production presets + 30 editorial style profiles
├── public/                # Web/Desktop favicon & emblem (versapyx.png)
├── scripts/               # Icon generator, batch builders, registry generators & upload schedulers
├── studio/src/            # 6-Workspace Dark/Light React 19 Studio UI + Studio Ops + Antigravity Control Center
├── tests/                 # 8 Pytest suites (41 tests) + TypeScript + Vite + Node + Playwright Chromium suites
├── versapyx-app.cmd       # One-click desktop app launcher (VersaPyxStudio.exe + pythonw fallback)
├── versapyx.cmd           # Primary CLI entrypoint (with filmcraft.cmd alias)
└── SKILL_REGISTRY.json    # Enriched schema registry of all 212 capabilities
```

<br/>

## 📚 Architecture & Platform Documentation Suite

- [MASTER_PLAN.md](./MASTER_PLAN.md) · [REPOSITORY_INVENTORY.md](./REPOSITORY_INVENTORY.md) · [CAPABILITY_MATRIX.md](./CAPABILITY_MATRIX.md)
- [SKILLS_REGISTRY.md](./SKILLS_REGISTRY.md) · [PRODUCT_REQUIREMENTS.md](./PRODUCT_REQUIREMENTS.md) · [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md)
- [TECH_STACK.md](./TECH_STACK.md) · [BACKEND_ARCHITECTURE.md](./BACKEND_ARCHITECTURE.md) · [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)
- [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md) · [UI_UX_BLUEPRINT.md](./UI_UX_BLUEPRINT.md) · [DESIGN_SYSTEM.md](./DESIGN_SYSTEM.md)
- [INTEGRATION_GUIDE.md](./INTEGRATION_GUIDE.md) · [SECURITY_AND_LICENSES.md](./SECURITY_AND_LICENSES.md) · [DEVELOPMENT_ROADMAP.md](./DEVELOPMENT_ROADMAP.md)
- [TEST_REPORT.md](./TEST_REPORT.md)

<br/>

## 🧪 Running Verification Tests

```powershell
# TypeScript & Vite Production Build
npm run typecheck
npm run build

# Node.js Multi-Engine Smoke Tests (Three.js, Three.Quarks, GSAP, Tweakpane, Remotion, Playwright Chromium)
npm run test:node

# Desktop Application Readiness Check
.\.venv\Scripts\python.exe -m engine.desktop_app --check

# Complete Post-Build Integration Suite (41/41 tests across 8 modules)
.\.venv\Scripts\python.exe -m pytest -v tests/test_platform_architecture.py tests/test_unslop_integration.py tests/test_framecap_integration.py tests/test_ytdlp_autoclip_postiz.py tests/test_zonos3_lemo_integration.py tests/test_studio_nle_mcp.py tests/test_studio_e2e_polish.py tests/test_filmcraft2_suite.py
```

<br/>

<!-- Tech Stack Continuous Marquee -->
<img src="./assets/readme/techscroll.svg" alt="VersaPyx Studio Technology Stack" width="100%" />

<br/>

<!-- Animated Signature Footer -->
<img src="./assets/readme/footer.svg" alt="VersaPyx Studio — Built by Aryan Pandey" width="100%" />
