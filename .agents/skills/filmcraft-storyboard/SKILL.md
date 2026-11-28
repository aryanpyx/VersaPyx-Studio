---
name: filmcraft-storyboard
description: Designs narrative arcs, pacing curves, visual identity, color palettes, typography pairings, and shot-by-shot storyboards aligned to user prompts and FilmCraft editing presets.
---

# FilmCraft Storyboard (`agents/creative_director.py`)

## Responsibilities
1. **Narrative Structure**: Hook -> Setup/Context -> Escalation/Action -> Proof/Climax -> Resolution & Brand Lockup.
2. **Visual Identity Lock**: Chooses one cohesive font pairing, 3-5 color tokens, one primary transition grammar, and one easing personality (`snapSettle`, `softLand`, `cinematicGlide`, `overshootPunch`).
3. **Shot Allocation**: Maps analyzed raw media to storyboard beats without repeating identical motion effects consecutively.
4. **Duration & Beat Math**: Enforces target runtime within +/- 0.5s and aligns shot durations to musical beat grids when `cutOnBeat` is enabled.

## Storyboard Schema
Each scene emits: `scene_id`, `role` (`hook`, `venue`, `build`, `mentor`, `climax`, `winners`, `outro`), `start_sec`, `duration_sec`, `media_ref`, `motion_template`, `title_text`, `subtitle_text`, `transition_in`, `vfx_profile`.
