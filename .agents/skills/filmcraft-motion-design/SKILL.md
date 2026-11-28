---
name: filmcraft-motion-design
description: Generates broadcast-grade kinetic typography, animated logos, lower thirds, masked text reveals, UI/website demos, parallax image-to-motion, animated infographics, and doodle animations using Remotion, GSAP, Anidoodle, Cinetic, Motionmaxxing, MG Styles 15, Huashu Art Motion, and Manim.
---

# FilmCraft Motion Design (`agents/motion_graphics.py`)

## Motion Principles (LottieFiles Motion Design Skill & Motionmaxxing)
- **Anticipation & Follow-Through**: Subtle counter-motion or scale pre-load before primary entrance; asymmetric exponential settle (`cubic-bezier(0.16, 1, 0.3, 1)`).
- **Hierarchy & Spacing**: Max 2 typographic weights per frame, tight display tracking (`-0.04em`), generous breathing margins (`>= 6%` landscape, `>= 10%` vertical).
- **No Generic Slideshows**: Every still image uses masked typography, parallax depth, subtle camera drift, or graphic callout integration rather than flat fade-slide boxes.
- **Tool Routing**:
  - `remotion` + `gsap`: Primary engine for kinetic typography, lower thirds, product cards, logo reveals, and UI animations.
  - `manim`: Mathematical formulas, vector diagrams, charts, and step-by-step technical callouts.
  - `anidoodle` / `huashu-art-motion`: Code-drawn doodles, editorial brushwork, and stylized explainer vignettes.
  - `reanimate`: Frame-by-frame motion cloning when user provides a reference video or URL.
