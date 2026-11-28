---
name: filmcraft-cinematic-vfx
description: Adds subtle, story-driven visual effects including Three.Quarks particles, React Postprocessing bloom and depth of field, film grain, motion blur, lens flares, light leaks, chromatic aberration, 3D camera motion, volumetric lighting, and glassmorphic compositing via Three.js, Blender 5.3, EffectCraft, and FFmpeg.
---

# FilmCraft Cinematic VFX (`agents/cinematic_vfx.py`)

## Design Rule
Effects must serve story clarity and atmosphere — never clutter typography or obscure faces and logos.

## Integrated VFX Modules
- **Three.js + Three.Quarks (`compositions/VfxParticles.tsx`)**: Procedural embers, bokeh motes, spark trails, and logo-reveal particle bursts.
- **React Postprocessing (`compositions/VfxScene3D.tsx`)**: Selective bloom, subtle chromatic aberration on impact transitions, vignette, and noise grain.
- **FFmpeg Filter Compositing**: Procedural film grain (`noise`), directional light-leak blend (`screen`/`add`), radial glow, and motion-blur frame blending (`tblend` / `minterpolate`).
- **EffectCraft (`tools/effectcraft/effectcraft.exe`)**: Optional external node/expression compositing bridge for `.ecproj` projects.
- **Blender (`filmcraft-blender`)**: Invoked when true 3D object renders, volumetric god-rays, or reflective 3D logo extrusions are requested and hardware permits.
