---
name: filmcraft-remotion
description: Builds and renders programmatic video timelines, kinetic typography, Three.js VFX overlays, animated captions, and multi-aspect compositions (16:9, 9:16, 1:1) using Remotion 4 and headless Chromium.
---

# FilmCraft Remotion Rendering (`compositions/` & `scripts/render_remotion.ts`)

## Best Practices
- Read timeline JSON (`projects/<id>/timeline.json`) as Remotion `inputProps` so compositions remain 100% data-driven and non-destructive.
- Keep `useCurrentFrame()` and `interpolate()` / `spring()` deterministic (never rely on untracked `Math.random()` or wall-clock `Date.now()`).
- Use `staticFile()` or local HTTP asset server URLs via FastAPI for raw video/image/audio inputs.
- Respect `concurrency` limits (`FILMCRAFT_RENDER_CONCURRENCY`, default 2 on 16 GB RAM / 4 GB VRAM systems).
- Pair with `remotion-best-practices` registered from `remotion-dev/skills`.
