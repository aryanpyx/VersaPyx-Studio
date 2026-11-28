# VersaPyx Studio AI Voice Model Guide (`VOICE_MODEL_GUIDE.md`)

## Unified Provider Architecture (`engine/voice/`)
VersaPyx Studio defaults strictly to **local, zero-cost voice synthesis** and never calls paid cloud TTS APIs without explicit user credentials and `allow_paid_api=True`.

## Evaluated Local Models (Code vs. Weights Licenses)
| Model | Code License | Weights License | VRAM | CPU Mode | Role in FilmCraft |
|---|---|---|---|---|---|
| **Kokoro TTS (82M)** | Apache-2.0 | Apache-2.0 | ~0.9 GB | Yes | Primary lightweight English/multilingual narrator |
| **Piper TTS** | GPL-3.0 | MIT / CC-BY (per voice) | 0 GB | Yes | Fast local ONNX CPU fallback (isolated subprocess) |
| **Sherpa-ONNX** | Apache-2.0 | Apache-2.0 / model-specific | 0 GB | Yes | Offline ONNX synthesis & ASR |
| **Indic Parler-TTS** | Apache-2.0 | Apache-2.0 | ~3.2 GB | Yes | Hindi, Indian English, and Hinglish narration |
| **IndicF5** | MIT | CC-BY-NC-4.0 (verify) | ~3.4 GB | No | Research evaluation for Indian languages |
| **Chatterbox TTS** | MIT | MIT | ~3.2 GB | No | Expressive narration (tight on 4GB VRAM) |
| **F5-TTS** | MIT | CC-BY-NC-4.0 | ~3.5 GB | No | Non-commercial reference synthesis unless licensed |
| **Qwen3-TTS** | Apache-2.0 | Apache-2.0 | ~4.0 GB | No | High-VRAM voice design |
| **CosyVoice** | Apache-2.0 | Apache-2.0 | ~4.0 GB | No | High-VRAM multilingual TTS |
| **Fish Speech** | BSD-3-Clause | CC-BY-NC-SA-4.0 | ~4.0 GB | No | Non-commercial weights restriction |
| **Coqui TTS (Idiap)** | MPL-2.0 | CPML (XTTS NC) | ~2.8 GB | Yes | XTTS requires commercial license outside evaluation |
| **Parler-TTS** | Apache-2.0 | Apache-2.0 | ~2.6 GB | Yes | Prompt-described speaker traits |
| **MeloTTS** | MIT | MIT | ~0.9 GB | Yes | Fast multilingual / Indian English |
| **OpenVoice** | MIT | MIT | ~1.4 GB | Yes | Authorized tone-color transfer |
| **StyleTTS2** | MIT | MIT / dataset-specific | ~2.2 GB | Yes | Expressive prosody |
| **Windows SAPI Offline** | OS Built-in | OS Built-in | 0 GB | Yes | Guaranteed zero-download offline Windows fallback |

## Long-Form Consistency & Authorization Rules
1. **Chunked Synthesis**: Scripts are split by `# Chapter` headings and sentence groups (`<= 240 chars`), synthesized individually, normalized to `-16 LUFS` at `48 kHz` stereo, and joined with natural pause WAVs (`0.35s`–`0.55s`).
2. **Pronunciation Dictionary**: Technical terms (`NVENC`, `FFmpeg`, `API`, `OSEN`) and Hinglish words are mapped in `models/registry/voice_registry.json`.
3. **Authorized Voice Cloning**: Cloning a human voice (`speaker_ref_wav`) raises `PermissionError` unless explicit `consent_verified=True` is provided, and `synthetic_disclosure=True` is logged in the manifest.
