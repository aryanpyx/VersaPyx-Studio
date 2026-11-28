---
name: filmcraft-video-editor
description: Automates clip selection, trimming, silence removal, jump cuts, J/L cuts, speed ramping, slow motion, smooth Ken Burns zoom, smart reframing, stabilization, freeze frames, match cuts, B-roll placement, and beat-synchronized timeline assembly.
---

# FilmCraft Intelligent Video Editor (`agents/video_editor.py`)

## Core Editing Operations
- **Beat-Synchronized Cuts**: Aligns clip boundaries to Librosa beat/onset timestamps (`cutOnBeat`).
- **Smart Reframe (16:9 <-> 9:16 <-> 1:1)**: Centers crop windows on detected face/subject saliency centroids rather than blind center crops.
- **J-Cuts & L-Cuts**: Offsets audio in/out by 0.25s–0.65s across narrative transitions when `useJLCuts` is enabled.
- **Speed Ramping & Slow Motion**: Applies FFmpeg `setpts` / `minterpolate` curves for high-energy moments or smooth 0.5x hero slow-motion.
- **Stabilization**: Applies FFmpeg `vidstabdetect` / `deshake` only when `media_intelligence` flags excessive handheld shake.
- **No Repetitive Motion**: Cycles push-in, pull-out, lateral drift, and static hold cleanly across adjacent stills/clips.
- **FilmCraft Native Bridge**: Optionally emits `.fcproj` / `filmcraft-cli` command batches for desktop inspection.
