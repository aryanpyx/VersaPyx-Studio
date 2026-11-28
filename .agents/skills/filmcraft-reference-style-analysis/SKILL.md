---
name: filmcraft-reference-style-analysis
description: Analyse supplied reference footage for pacing, cut cadence, and editorial principles without copying assets.
---

# FilmCraft Reference Style Analysis

**Category:** A — Creative Direction and Storytelling (`#008`)

## Activation Conditions
- Activated dynamically by `filmcraft-dynamic-skill-router` when the editing brief, media metadata, or workflow stage requires **reference style analysis**.
- Can also be invoked directly via `engine/orchestration/skill_exec.py`.

## Supported Inputs
- Structured `TimelineSpec`, `MediaAssetReport[]`, creative brief parameters, or media file paths (`Raw Clips/`, `Raw Images/`, `inputs/`).

## Expected Outputs
- Deterministic JSON diagnostics, updated timeline/storyboard metadata, or validated media artifacts stored under `projects/<project_id>/` or `outputs/`.

## Professional Workflow Instructions
1. Read current hardware mode (`HARDWARE_PROFILE.json` / `engine.hardware.detect_hardware()`) and non-destructive media inventory.
2. Execute the domain logic via `engine.orchestration.skill_exec.execute_skill("filmcraft-reference-style-analysis", params)` without mutating source files.
3. Validate outputs against FilmCraft quality standards (aspect ratio, safe zones, LUFS, container integrity) before passing downstream.

## Required Tools & Dependencies
- Core: Python `.venv`, `FFmpeg`/`FFprobe`, `OpenCV`, `NumPy`, `Pydantic`.
- Optional per task: `Librosa`, `WhisperX`, `Remotion`, `Three.Quarks`, `Manim`, `Blender 5.3`, `VoiceEngine`.

## Executable Entrypoint
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec filmcraft-reference-style-analysis '{"prompt": "Sample brief"}'
```

## Quality Standards
- Preserve original raw footage and brand logos cleanly.
- Never fabricate missing facts, unsupported installations, or unverified metrics.
- Enforce frame-accurate integer-tick timing (`254,016,000,000` ticks/s) and EBU R128 audio targets.

## Error Handling & Fallback Strategies
- If optional GPU/AI weights are unavailable or VRAM is constrained, automatically switch to CPU/FFmpeg/local-OS fallback and record the fallback in the output metadata.

## Example
- Invoking `filmcraft-reference-style-analysis` via CLI or Python API returns structured execution telemetry and artifact paths ready for downstream timeline composition.

## Automated Validation Test
```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_filmcraft2_suite.py -k "skills"
```
