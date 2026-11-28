---
name: filmcraft-color-grading
description: Performs exposure and white balance correction, highlight/shadow recovery, shot-to-shot color matching, skin-tone preservation, film emulation, and applies 8 curated cinematic grading presets via 3D LUTs and FFmpeg color filters.
---

# FilmCraft Professional Color Grading (`agents/color_grading.py`)

## Supported Grading Presets
1. `cinematic-teal-and-orange`
2. `warm-nostalgic-film`
3. `dark-luxury`
4. `clean-commercial`
5. `documentary`
6. `vintage`
7. `modern-technology`
8. `high-contrast-event-recap`

## Pipeline
1. Analyze each clip's luma mean, shadow/highlight clipping, and RGB balance via OpenCV/NumPy.
2. Compute shot-to-shot exposure & white balance normalization offsets toward sequence baseline.
3. Protect skin-tone vector hue range (`hue ~15..45 deg`) against excessive cyan/magenta shifts.
4. Apply deterministic `.cube` 3D LUT (generated into `assets/luts/`) + FFmpeg `eq` / `colorbalance` / `vignette` chain.
