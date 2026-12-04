---
name: lemo-opuscar
description: Direct and produce procedural films made completely in code across 99 film styles in 15 categories (Editorial, Painting, Sketch, Traditional Craft, Printmaking, Graphic & Type, Line Diagrams, Cartoons, Games, Film & Tape, Screens & Interfaces, Light & Lines, 3D & Miniature, Instruments & Evidence, Data & Maps). Use when asked to create a stylized film, explainer, title sequence, motion piece, or Lemo-Opuscar style production inside VersaPyx Studio.
---

# Lemo-Opuscar (Procedural Film Styles)

Integrated inside VersaPyx Studio at `integrations/repos/lemo-opuscar` (`LEMO_OPUSCAR_HOME`).
Every film is built deterministically in code (`window.render(t)`, Canvas 2D / Three.js / WebGL2), rendered via headless Chrome + FFmpeg, paired with procedural SFX, music/stems, word-timed subtitles, and EBU R128 `-14 LUFS` mastering.

## Paths & Environment
- Library root: `integrations/repos/lemo-opuscar`
- Style index (`100` style definitions on disk in `styles/*/style.json`): `integrations/repos/lemo-opuscar/styles/README.md`
- Director & Technique guides:
  - `integrations/repos/lemo-opuscar/AGENTS.md`
  - `integrations/repos/lemo-opuscar/DIRECTOR.md`
  - `integrations/repos/lemo-opuscar/TECHNIQUE.md`
  - `integrations/repos/lemo-opuscar/core/README.md`
- Node dependencies: `integrations/repos/lemo-opuscar/node_modules/` (`playwright-core`, `three`)
- Python core venv: `integrations/repos/lemo-opuscar/.venv/Scripts/python.exe` (`numpy`, `scipy`, `soundfile`, `soxr`, `pillow`, `fonttools`)
- Headless Chrome (Windows): set `PLAYWRIGHT_CHROME` or resolve automatically via `integrations.py.lemo_opuscar.find_playwright_chrome()` (`%LOCALAPPDATA%\ms-playwright\chromium_headless_shell-*`).

## Quick Usage (Python Bridge & CLI)
Inspect styles and health via VersaPyx skill runner:
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec lemo-opuscar '{"query": "blueprint"}'
```

Run core page renderers directly from `integrations/repos/lemo-opuscar`:
```powershell
powershell -ExecutionPolicy Bypass -File ".agents/skills/lemo-opuscar/scripts/setup.ps1"
node core/render/still.mjs "..\..\projects\<film>" 1.0 --out "..\..\projects\<film>\stills"
node core/render/video.mjs "..\..\projects\<film>" --fps 24 --workers 2 --out "..\..\projects\<film>\out\video.mp4"
node core/render/readcheck.mjs "..\..\projects\<film>"
```

## Mandatory Rules & Licensing
1. Never build or mutate files inside `integrations/repos/lemo-opuscar/styles/`; place user films in `projects/<film_name>/` (or `integrations/repos/lemo-opuscar/films/<film_name>/`).
2. Write `TREATMENT.md` and read `styles/<slug>/STYLE.md` before consulting `DEMO.md`.
3. Styles marked with `needs: ["image-generation"]` (such as `text-flash-cuts`, `comic-history`, `manga-panels`) require an external image generator or user-supplied imagery.
4. Licensing: Code (`core/`, `tools/`, `styleboard/`, `plugin/`) is `MIT`; documentation & style prompts are `CC BY-NC 4.0` with an additional royalty-free permission grant to create and deliver commercial/client films outside `styles/`.
