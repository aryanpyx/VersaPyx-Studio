# VersaPyx Studio — Master Orchestration Instructions (`AGENTS.md`)

VersaPyx Studio is an autonomous, hardware-aware AI video editing and motion design studio inside this workspace.
It preserves full compatibility with `.fcproj` native desktop NLE workflows (`filmcraft.exe`), `Raw Clips/`, `Raw Images/`, and scales effortlessly from 15-second social Reels/Shorts to 60–120 minute multi-chapter documentaries.

## Master Architecture & Registries

- **Skills (`SKILL_REGISTRY.json`, `.agents/skills/`)**: 14 core FilmCraft 1.0 skills + 150 specialized FilmCraft 2.0 skills (Categories A–O) + 48 registered upstream/MCP/Blender skills (212 total). Dynamically routed via `engine/orchestration/skill_router.py` and executed via `engine/orchestration/skill_exec.py`.
- **Presets & Styles (`presets/`)**: 20 FilmCraft 1.0 production presets (`presets/presets.json`) + 30 FilmCraft 2.0 editorial style profiles (`presets/styles_30.json`).
- **Editorial Brain (`engine/editorial/brain.py`)**: 10-factor configurable shot scoring and senior-editor anti-slop guardrails.
- **Voice Engine (`engine/voice/`)**: Unified local-first TTS (`kokoro`, `piper`, `sherpa-onnx`, `windows-sapi-offline`, plus optional opt-in cloud adapters) with chunked chapter narration and pronunciation control.
- **Long-Form Engine (`engine/timeline/longform.py`)**: `Project -> Acts -> Chapters -> Scenes -> Shots -> Frames` using exact `254,016,000,000` ticks/s, normalized chapter chunks, and checkpoint/resume (`checkpoints/<project_id>/`).
- **6-Pass Quality Review (`engine/quality/review.py`)**: Technical Editor, Senior Creative Editor, Motion Graphics Designer, Professional Colourist, Sound Engineer, Final Production Supervisor.
- **Registries & Reports**: `SKILL_REGISTRY.json`, `MODEL_REGISTRY.json`, `TOOL_REGISTRY.json`, `HARDWARE_PROFILE.json`, `DEPENDENCY_MANIFEST.json`, `LICENSE_REPORT.json`, `RENDER_CONFIG.json`, `INSTALLATION_REPORT.md`.

## Mandatory Operating Rules

1. **Preserve Original Media**: Never overwrite files in `Raw Clips/`, `Raw Images/`, or `inputs/`.
2. **Dynamic Skill Selection**: Route only required skills for the user's brief and hardware tier (`low-resource`, `balanced`, `high-performance`).
3. **Truthful Reporting & Licences**: Separate code licenses from model-weight licenses. Verify audio licenses (CC0/CC-BY/Openverse) before commercial export. Never fabricate installations, quotes, winners, or test results.
4. **Budget & Hardware Awareness**: Estimate render storage, memory, and time via `estimate_render_budget()` before large jobs; use proxies and chunked rendering for >5-minute videos; never load 2-hour raw footage monolithically into RAM.
5. **No Paid APIs Without Consent**: Default strictly to local tools and models unless the user explicitly provides credentials and spending authorization.
6. **Quality Gate**: Every output must pass FFprobe inspection and 6-pass review before being marked complete.
