# FilmCraft 2.0 Installation & Implementation Report

Generated: `2026-12-16T13:10:27.391014+00:00`

## Hardware Profile
- **OS**: Windows (AMD64)
- **CPU**: 6 physical / 12 logical cores
- **RAM**: 15.73 GB total (4.13 GB free)
- **Disk Free**: 33.14 GB
- **GPU**: NVIDIA GeForce RTX 3050 Laptop GPU (4096 MB VRAM) · CUDA=True (12.8) · NVENC H.264=True · NVENC HEVC=True
- **Mode**: `balanced` (low_memory_mode=`True`, concurrency=`2`)

## Phase 2 Repositories (18/18 Verified & Integrated)
- Verified integrated/installed: **18 / 18**

| # | Repository | Status | License | Version / Commit |
|---|---|---|---|---|
| 1 | Reanimate | installed | MIT | `3f7a55a298` |
| 2 | Motion Design Skill | installed | MIT | `d77a9fc8cb` |
| 3 | MG Styles 15 | installed | MIT | `3164c24e18` |
| 4 | Huashu Art Motion | installed | MIT | `a97c45018d` |
| 5 | Anidoodle | installed | Apache-2.0 | `4ae27d2c28` |
| 6 | Manim | installed | MIT | `0.22.1` |
| 7 | Blender Skills | installed | MIT | `1a1cc6c493` |
| 8 | Three.Quarks | installed | MIT | `0.18.0` |
| 9 | React Postprocessing | installed | MIT | `3.2.2` |
| 10 | Tweakpane | installed | MIT | `4.0.5` |
| 11 | EffectCraft | installed | Apache-2.0 | `0.25.1` |
| 12 | Cinetic | installed | MIT | `f4bbfc8448` |
| 13 | Motionmaxxing | installed | Apache-2.0 | `8c8ec0f2a6` |
| 14 | Openverse | api-integrated | MIT | `https://api.openverse.org/v1/audio/` |
| 15 | Librosa | installed | ISC | `0.11.0` |
| 16 | WhisperX | installed | BSD-2-Clause | `3.8.6` |
| 17 | Remotion Skills | installed | Remotion License / MIT skills | `a3f4098a2a` |
| 18 | FFmpeg | installed | LGPL-2.1+ / GPL-2+ (full build) | `C:\ffmpeg\bin\ffmpeg.EXE` |

## Extended Integrated Repositories (ZONOS3-Mini, Lemo-Opuscar, Unslop, Framecap, yt-dlp, AutoClip & Postiz)
| Repository | Status | License Summary | Version / Commit |
|---|---|---|---|
| Zyphra ZONOS3-Mini | installed-py312-isolated-lazy-weights | MIT (code & weights; third-party notices incl. FuseAlign Apache-2.0, NeMo Apache-2.0, CLDR Unicode-3.0) | `a50e14117d` |
| Lemo-Opuscar | installed | MIT (code) / CC-BY-NC-4.0 + commercial client film permission (docs & prompts) / CC-BY-4.0 (demos) | `439b98af08` |
| Unslop (HeyDamir) | installed | CC-BY-4.0 (attribution: Damir Sokolovsky / @heydamir) | `620163eedb` |
| Framecap (Caption Studio) | installed | MIT (Copyright (c) 2026 Abhay Pratap Singh) | `06ea4ea877` |
| yt-dlp | installed | Unlicense | `6f132dc1ce` |
| AutoClip | installed | MIT (Copyright (c) 2024 AutoClip Team) | `9643ff4fa1` |
| Postiz (gitroomhq/postiz-app) | installed | AGPL-3.0 (HTTP REST client boundary + self-host compose) | `b4b7d80fe2` |
| ClipsAI | quarantined-optional-uninstalled-deps | MIT | `8e73c8adc1` |
| LXGIC Clipper | skill-wrapped-external-daemon | MIT | `bd9ec9b372` |
| OpenShorts | patterns-integrated-core-only | MIT core (cloud/ directory source-available commercial-restricted; excluded from runtime) | `cc07e6d1cd` |
| YouTube Clipper Skill | skill-wrapped | MIT | `f31f077ee0` |
| Chatterbox Multilingual TTS | weights-cached-optional | MIT | `ab55923c27` |
| Praxy Indic Normalizer | installed-routing-and-normalizer | MIT | `23ab8d1f37` |
| Indic Voice (Kokoro Fork) | installed-upstream-weights-incomplete | Apache-2.0 | `57240e7795` |
| SynTTS Hinglish | quarantined-weights-disabled | Apache-2.0 (unverified — no LICENSE file in repo; HF repo disabled) | `37fc964379` |
| Indic TTS | quarantined-legacy-coqui-deps | MIT | `ad2461c22c` |

## Part 2 Candidate Repositories (50 Evaluated)
- GitHub repos verified via `git ls-remote`: **49 / 50** (`microsoft/onnxruntime` GitHub repo returned HTTP 404; installed via official PyPI `onnxruntime==1.32.0` / `onnxruntime.ai`).
- Directly installed into active environment: **18** compatible tools/libraries (`scenedetect`, `auto-editor`, `opentimelineio`, `av`, `opencv-python`, `open-clip-torch`, `silero-vad`, `faster-whisper`, `pyannote-audio`, `pydub`, `pedalboard`, `onnxruntime`, `transformers`, `faiss-cpu`, `lottie-web`, `gsap`, `pixi.js`, `motion`, `Blender 5.3.0`).
- Heavy overlapping/unneeded GPU frameworks (`ComfyUI`, `SAM2`, `BasicSR`, `Real-ESRGAN`, `CodeFormer`, `ProPainter`, `RAFT`, `Temporal`, `Celery`, `Ray`, `Chroma`) kept as optional non-mandatory candidates to preserve 4 GB VRAM & laptop disk headroom.

## Registered Skills
- Total skills in `SKILL_REGISTRY.json`: **212** (14 Core 1.0 + 150 Specialized 2.0 + 48 Upstream Repo Skills)
