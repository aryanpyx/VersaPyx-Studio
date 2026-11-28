---
name: filmcraft-caption-engine
description: Transcribes audio using WhisperX with word-level timestamps, optional speaker diarization, English/Hindi/Hinglish support, safe-zone collision avoidance, kinetic keyword highlighting, and SRT/VTT/JSON exports.
---

# FilmCraft Caption Intelligence (`agents/caption_engine.py`)

## Capabilities
- **WhisperX ASR + Wav2Vec2 Alignment**: Generates exact word-level start/end timestamps (`whisperx.load_model`, `whisperx.align`) on GPU (CUDA float16/int8) with automatic CPU int8 fallback.
- **Languages**: Supports English (`en`), Hindi (`hi`, Devanagari or transliterated Hinglish), and mixed Hinglish speech.
- **Speaker Segmentation**: Supports pyannote diarization when `HF_TOKEN` is configured, gracefully falling back to single/turn-segmented captions when unavailable.
- **Exports**: Writes `.srt`, `.vtt`, and word-timed `.json` (compatible with `@remotion/captions` and Remotion `CaptionOverlay`).
- **Visual Placement**: Respects `safeMarginPct` and avoids lower thirds or logo overlays.
