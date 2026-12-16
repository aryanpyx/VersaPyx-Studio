# VersaPyx Studio — Master Architecture & Implementation Plan

> **Document Scope**: Unified software plan consolidating workspace repositories, skills, AI models, scripts, pipelines, database schema, security controls, UI/UX, and test gates into **VersaPyx Studio v2.1.0**.

## 1. Executive Synthesis
VersaPyx Studio consolidates **25 cloned repositories** under `integrations/repos/`, **212 skills** across `.agents/skills/`, **10 domain agents**, **14 Python integration bridges**, **Remotion 4 + Three.js + Blender 5.3 + Manim**, **FFmpeg NVENC**, and **local-first neural voice engines** into one modular Windows desktop and web NLE workstation paired with **Antigravity MCP (21 tools)**.

## 2. Core Consolidation Principles
1. **Wrap, Don't Rewrite Working Core Engines**: Preserve FFmpeg (`ffmpeg_engine.py`), Remotion 4 (`compositions/`), Blender 5.3 (`blender_runner.py`), AutoClip zero-key (`autoclip_bridge.py`), yt-dlp (`ytdlp_bridge.py`), Framecap SRT studio (`framecap_bridge.py`), Unslop (`unslop_bridge.py`), ZONOS3-Mini (`zonos3_client.py`), Lemo-Opuscar (`lemo_opuscar.py`), and Postiz REST isolation (`postiz_bridge.py`).
2. **Quarantine Redundant, Uninstalled, or License-Restricted Repos**: Keep incompatible (`indic-tts`), uninstalled/Windows-blocked (`clipsai`, `reanimate`, `lxgic-clipper`, `openshorts`, `mg-styles-15`, `anidoodle`, `indic-voice`), or broken (`syntts`) repos isolated cleanly without polluting runtime imports.
3. **Respect Commercial & Open-Source Boundaries**: Isolate GPL-3+ binaries (`blender.exe`, `ffmpeg.exe`) via subprocess CLI, isolate AGPL-3.0 `postiz-app` via strict REST `/public/v1/*` + offline bundles, gate `chatterbox`/`zonos3` voice cloning behind explicit consent + `weights_only` safety, keep `lemo-opuscar` NC docs/prompts unbundled, and attribute CC-BY-4.0 creators (`@heydamir`, AI4Bharat/Rasa `indic-tiny-tts-hindi`).
4. **Upgrade Persistence, Orchestration & Security**:
   - Unified SQLite WAL database (`data/versapyx.db`) alongside backward-compatible `.fcproj` and JSON project folders.
   - Standardized 212-skill registry metadata, untrusted `SKILL.md` validator, DB-persisted enable/disable controls, workflow DAG/sequence runner, and approval gates for sensitive actions.
   - Bounded concurrency worker queue, real video/image pixel scopes, functional YouTube livestream clipping, persistent Tweakpane/markers, Light+Dark accessible design system, and path/SSRF/secret hardening.

## 3. Master Architecture Overview

```mermaid
flowchart TB
    User["Creator / Editor (Desktop EdgeWebView2 EXE or Vite Browser UI)"]
    AG["Antigravity IDE / Agent (21 MCP Tools over stdio)"]

    User -->|HTTP & WebSocket| API["FastAPI Gateway & Security Layer (:8420)"]
    AG -->|JSON-RPC stdio + /api/studio/notify| MCP["MCP Server (engine/mcp_server.py)"]
    MCP --> API

    API --> DB["Unified SQLite Store (data/versapyx.db, WAL)"]
    API --> Queue["Bounded Job Queue (ThreadPoolExecutor + Cancellation)"]
    API --> Orch["AI Orchestrator & Approval Gate"]
    API --> Skills["Centralized Skills & Workflow Engine (212 Skills)"]

    Orch --> Skills
    Skills --> Bridges["Typed Bridges (integrations/py/*) & Agents (agents/*)"]
    Queue --> Bridges

    Bridges --> Media["Media Core: FFmpeg NVENC, OpenCV, YuNet, WhisperX, Librosa"]
    Bridges --> Motion["Visual Core: Remotion 4, Three.Quarks, Blender 5.3, Manim, Lemo, Unslop"]
    Bridges --> Voice["Voice Core: Chatterbox V3, Kokoro, Praxy, ZONOS3-Mini, Indic-Tiny, SAPI"]
    Bridges --> Publish["Acquire & Deliver: yt-dlp, AutoClip, Framecap SRT, Postiz REST, .fcproj"]
```

## 4. Linked Architectural Specifications
- Inventory & Consolidation: [REPOSITORY_INVENTORY.md](./REPOSITORY_INVENTORY.md) · [CAPABILITY_MATRIX.md](./CAPABILITY_MATRIX.md)
- Product & Roadmap: [PRODUCT_REQUIREMENTS.md](./PRODUCT_REQUIREMENTS.md) · [DEVELOPMENT_ROADMAP.md](./DEVELOPMENT_ROADMAP.md)
- System, Backend & Data: [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md) · [TECH_STACK.md](./TECH_STACK.md) · [BACKEND_ARCHITECTURE.md](./BACKEND_ARCHITECTURE.md) · [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md)
- Skills, APIs & Integrations: [SKILLS_REGISTRY.md](./SKILLS_REGISTRY.md) · [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) · [INTEGRATION_GUIDE.md](./INTEGRATION_GUIDE.md)
- UI/UX & Security: [UI_UX_BLUEPRINT.md](./UI_UX_BLUEPRINT.md) · [DESIGN_SYSTEM.md](./DESIGN_SYSTEM.md) · [SECURITY_AND_LICENSES.md](./SECURITY_AND_LICENSES.md)
- Quality & Usage: [TEST_REPORT.md](./TEST_REPORT.md) · [README.md](./README.md)
