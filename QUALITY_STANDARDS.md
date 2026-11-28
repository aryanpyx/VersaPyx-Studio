# VersaPyx Studio Quality Standards (`QUALITY_STANDARDS.md`)

## 1. Visual & Editorial Discipline
- **Story First**: Every cut, B-roll insert, zoom, particle effect, and graphic must clarify or heighten the narrative.
- **Anti-Slop Rules**:
  - Never emit generic slideshow cards with repetitive fade-slide-zoom boxes.
  - Never repeat identical camera motions across consecutive shots.
  - Never apply random transitions without beat or narrative motivation.
  - Never distort human faces or brand logos (use saliency/face-aware smart reframing and preserve aspect ratios).
  - Never invent missing event facts, speaker identities, quotes, or winners.

## 2. Motion Graphics & Typography
- **Easing & Choreography**: Follow anticipation, asymmetric exponential settle (`snapSettle`, `softLand`, `cinematicGlide`), and staggered hierarchy (`3` frames per display word).
- **Safe Margins**: Maintain at least `6%` margins in `16:9` / `1:1` and `10–12%` vertical safe margins in `9:16` Reels/Shorts so captions and lower thirds never collide or clip behind platform UI.

## 3. Colour & Skin Tones
- Normalize exposure and white balance shot-to-shot before applying a single sequence look.
- Apply `.cube` 3D LUTs with skin-tone hue vector protection (`~26°` hue damping) so faces stay natural.
- Conform output cleanly to Rec.709 `yuv420p` unless HDR is explicitly requested.

## 4. Audio & Loudness
- Clean dialogue with high-pass (`85 Hz`), spectral denoise (`afftdn`), and compression before mixing.
- Duck music beds beneath speech (`-11` to `-18 dB` depending on genre).
- Master final exports to `-14 LUFS` (social/event) or `-16 LUFS` (documentary/interview), with true peak `<= -1.5 dBTP` (auto-repaired if `> -0.2 dBFS`).
- Verify open/commercial audio licenses (`CC0`, `PDM`, `CC-BY`, `CC-BY-SA`) and save attribution metadata.

## 5. 6-Pass Automated Review
Every rendered video runs through:
1. Technical Editor (FFprobe container/streams, resolution, FPS, black/frozen frames)
2. Senior Creative Editor (anti-slop checks, asset diversity, pacing)
3. Motion Graphics Designer (safe margins, title bounds)
4. Professional Colourist (LUT consistency, Rec.709 compliance)
5. Sound Engineer (LUFS, true-peak clipping, audio track presence)
6. Final Production Supervisor (duration tolerance, subtitle bounds, license verification)

> **Note:** Internal diagnostic scores summarize automated checks only and are never presented as subjective human proof of creative excellence.
