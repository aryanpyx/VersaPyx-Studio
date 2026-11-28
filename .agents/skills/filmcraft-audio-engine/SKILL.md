---
name: filmcraft-audio-engine
description: Handles beat and tempo analysis with Librosa, openly licensed music discovery via the Openverse API with strict license/attribution verification, FFmpeg noise reduction, EBU R128 loudness normalization, sidechain voiceover ducking, and synthesized/SFX transitions (risers, whooshes, impacts).
---

# FilmCraft Sound Designer (`agents/sound_designer.py`)

## Capabilities
1. **Beat & Tempo Intelligence (Librosa)**: Extracts BPM (`tempo`), beat timestamps (`beat_times`), onset strength peaks (`onset_times`), and energy envelope for cut synchronization.
2. **Openverse Licensed Audio (`integrations/py/openverse_client.py`)**: Queries `https://api.openverse.org/v1/audio/` filtering strictly for commercial-friendly open licenses (`cc0`, `pdm`, `by`, `by-sa`), records creator, URL, license, and attribution into `projects/<id>/audio_licenses.json`. Never downloads `nc`/`nd` tracks for commercial outputs without warning.
3. **Speech Cleanup & Mixing (FFmpeg)**:
   - Spectral denoise (`afftdn`), high-pass rumble removal (`highpass=f=85`), compression (`acompressor`), and EBU R128 loudness (`loudnorm=I=-14:TP=-1.5:LRA=11`).
   - Automatic sidechain ducking (`sidechaincompress`) of background music under voiceover/dialogue.
4. **SFX Layering**: Procedural or curated CC0 whooshes, risers, impacts, and smooth fade-in/fade-out curves.
