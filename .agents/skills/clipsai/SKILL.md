---
name: clipsai
description: Open-source MIT Python clipping toolkit (from ClipsAI/clipsai) for transcript-based topic segmentation and active-speaker 9:16 vertical resizing.
---

# ClipsAI Segmentation & Resizing (`integrations/repos/clipsai`)

**License:** MIT (`https://github.com/ClipsAI/clipsai`)

## Capabilities
- **Transcript Segmentation (`clip_finder`)**: Identifies coherent self-contained clip boundaries from timestamped Whisper/WhisperX transcripts so clips start on clear hooks and end on clean punchlines/resolutions.
- **Speaker-Aware Vertical Resize**: Tracks speakers across landscape scenes to maintain 9:16 portrait focus for Reels and Shorts.

## Execution in FilmCraft 2.0
Invoked via `filmcraft-youtube-livestream-clipper`, `filmcraft-transcript-based-editing`, and `filmcraft-smart-reframing`.

