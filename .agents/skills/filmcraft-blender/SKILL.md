---
name: filmcraft-blender
description: Orchestrates headless Blender 5.3 Python scripting for 3D logo extrusions, volumetric title cards, studio lighting setups, and transparent RGBA pass renders compatible with FilmCraft timelines.
---

# FilmCraft Blender 5.3 Pipeline (`integrations/py/blender_runner.py`)

## When to Invoke
Invoke only when a brief explicitly benefits from true 3D geometry, beveled brand logos, volumetric spotlights, or reflective studio turntables — and `engine/hardware.py` confirms sufficient RAM/GPU headroom.

## Execution Pattern
- Binary: `tools/blender/blender-5.3.0-windows-x64/blender.exe`
- Run headlessly: `blender -b -P integrations/py/blender_3d_logo.py -- --text "OSEN" --out previews/logo_3d.mp4`
- Use `CYCLES` with GPU/OPTIX/CUDA when available, or fast `BLENDER_EEVEE_NEXT` (EEVEE) for rapid preview/laptop compatibility.
- Consult the registered `blender-*` skills from `EL4CTEO/blender-skills` for lighting, PBR materials, geometry nodes, and asset QA.
