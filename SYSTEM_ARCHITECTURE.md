# System Architecture — VersaPyx Studio

## 1. Architecture Pattern
VersaPyx Studio adopts a **Local Modular Monolith + Adapter Bridge Architecture**:
- **Single-Host Runtime**: A FastAPI/Uvicorn backend (`:8420`) acts simultaneously as REST API, WebSocket event bus, bounded background worker orchestrator, and static UI host for the compiled React 19 + Remotion 4 application (`dist/`), wrapped in Windows EdgeWebView2 (`VersaPyxStudio.exe`).
- **Rationale**: Eliminates unnecessary distributed broker infrastructure (no mandatory Docker/Redis/Postgres) while providing native SQLite WAL transactional state, hardware-aware concurrency (`ThreadPoolExecutor`), clean subprocess/REST boundaries around external repos/licenses, and zero-latency Antigravity MCP local IPC.

## 2. System Topology Diagram

```mermaid
flowchart TB
    subgraph ClientTier["Presentation Tier"]
        Desktop["VersaPyxStudio.exe (C# + EdgeWebView2)"]
        Browser["Browser UI (React 19 + Vite :5173 / :8420)"]
        FramecapUI["Framecap Studio (/framecap)"]
        AG["Antigravity IDE (MCP Client)"]
    end

    subgraph GatewayTier["API Gateway & Control Plane (FastAPI :8420)"]
        Sec["engine/security.py (Path Containment, SSRF, CORS, DPAPI Secrets)"]
        REST["REST Endpoints (/api/*)"]
        WS["WebSocket Hub (/ws/studio, /ws/jobs/{id})"]
        MCP["MCP stdio Server (engine/mcp_server.py - 19 Tools)"]
    end

    subgraph OrchestrationTier["Centralized Execution & AI Tier"]
        DB[("SQLite WAL DB\ndata/versapyx.db")]
        SkillEng["Skill Registry & Validator (212 Skills)"]
        WorkflowEng["Sequential/Parallel Workflow Runner"]
        AIOrch["AI Orchestrator & Approval Gate"]
        JobQ["Bounded Job Queue (Hardware-Scaled Workers)"]
    end

    subgraph ProcessingTier["Adapters & Rendering Engines"]
        Media["Media Intelligence + OpenCV + YuNet + WhisperX + Librosa"]
        Render["Remotion 4 + Three.Quarks + Blender 5.3 + Manim + FFmpeg NVENC"]
        Voice["Chatterbox V3 + Kokoro + Praxy + ZONOS3-Mini + Windows SAPI"]
        Ext["yt-dlp + AutoClip + Unslop + Lemo-Opuscar + Postiz REST"]
    end

    Desktop --> REST & WS
    Browser --> REST & WS
    FramecapUI --> REST
    AG -->|stdio JSON-RPC| MCP
    MCP -->|HTTP notify + core calls| REST

    REST --> Sec --> AIOrch & SkillEng & WorkflowEng & JobQ
    AIOrch & SkillEng & WorkflowEng & JobQ <--> DB
    WorkflowEng --> SkillEng
    SkillEng & JobQ --> Media & Render & Voice & Ext
    JobQ -->|Progress/Events| WS
```

## 3. Execution Lifecycle (Request -> Render -> QA -> Storage)

```mermaid
sequenceDiagram
    actor User as Editor / Antigravity
    participant UI as Studio UI / MCP
    participant API as FastAPI + Security
    participant DB as SQLite (versapyx.db)
    participant Queue as Bounded Worker Pool
    participant Eng as Pipeline / Skill Engine
    participant QA as 6-Pass Review

    User->>UI: Submit brief / NLE edit / Workflow
    UI->>API: POST /api/render or /api/workflows/{id}/run
    API->>API: Validate inputs, paths, permissions & skill status
    API->>DB: Insert job (queued) + execution_log
    API-->>UI: 200 { job_id, correlation_id }
    Queue->>DB: Mark job running
    Queue->>Eng: Execute pipeline steps (media -> audio -> render)
    loop Progress Updates
        Eng-->>Queue: emit(pct, msg)
        Queue->>DB: Update job progress
        Queue-->>UI: WS /ws/jobs/{id} & /ws/studio event
    end
    Eng->>QA: Run 6-Pass Review & Peak Repair
    QA-->>Eng: QAReport + six_pass_review.json
    Eng->>DB: Save output record, project timeline, completion log
    Queue->>DB: Mark job completed
    Queue-->>UI: WS completion broadcast + downloadable master
```

## 4. Data Flow & State Synchronization
1. **Media Ingestion**: Raw files in `Raw Clips/`, `Raw Images/`, `inputs/` remain strictly read-only. OpenCV/FFprobe/Librosa metadata is cached by `(path, mtime_ns, size)` in both `assets` SQLite table and `cache/*.json` fast caches.
2. **Timeline & History**: Post-generation NLE edits (`split`, `trim`, `update`, `add`, `delete`, `copilot`, `visual_adjustments`, `markers`) persist transactionally to SQLite `projects` + backward-compatible `projects/<id>/timeline.json` and `history.json`, broadcasting delta timelines to all `/ws/studio` subscribers.
3. **Antigravity Real-Time Bridge**: Any MCP tool invoked by Antigravity updates the shared timeline/project state and notifies FastAPI (`/api/studio/notify`), immediately refreshing the desktop NLE canvas and logging to `execution_logs`.
