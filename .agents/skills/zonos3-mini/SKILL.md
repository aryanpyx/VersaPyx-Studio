---
name: zonos3-mini
description: Expressive 44-language neural TTS, zero-shot voice cloning, speech-edit infill, LACI alignment-guarded decoding, Rust text normalization, and emotion/accent steering using Zyphra ZONOS3-Mini inside VersaPyx Studio.
---

# Zyphra ZONOS3-Mini

Integrated inside VersaPyx Studio at `integrations/repos/ZONOS3-Mini` (MIT license; third-party notices in `integrations/repos/ZONOS3-Mini/NOTICE`).

## Isolated Runtime & Windows Compatibility
- **Why isolated `.venv`**: `ZONOS3-Mini` requires Python `>=3.12`, whereas the primary VersaPyx workspace `.venv` runs Python `3.11.9`.
- **Installed Python 3.12 runtime**: `integrations/repos/ZONOS3-Mini/.venv/Scripts/python.exe` (`zonos3`, `fusealign-hub`, `zyphra-textnorm`, CUDA PyTorch 2.9.1, `transformers 4.57.3`, `kernels`, `gguf`).
- **Windows platform notes**:
  - `servers/sgl` is Linux-only (`flashinfer`/`sgl_kernel`).
  - `servers/ggml` native C++ build requires CMake + MSVC + Vulkan/CUDA toolchains (not prebuilt on this host); once built, `zonos3-cli.exe` / `zonos3-server.exe` are auto-detected by `integrations/py/zonos3_client.py`.
  - `pyicu-wheels` has no Windows PyPI wheel and is only lazily imported by `zonos3.tts.align_text.cjk_words()` on unspaced CJK segmentation; all 44-language non-CJK speech normalization (`zyphra_textnorm`), HTTP client, reference inference, and GGUF tools operate on Windows.
- **Model Weights Policy (Lazy Download)**: Release checkpoints on Hugging Face (`Zyphra/ZONOS3-Mini`, `~9 GB` full or `0.66 GB` quantized `backbone-ptq.gguf`) are **NOT** pre-downloaded. Supply `ZONOS3_SERVER_URL`, local weights under `models/zonos3_mini`, `ZONOS3_MODEL_PATH`, or `allow_hf_download=True`.

## Usage in VersaPyx Studio
Probe live readiness:
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec zonos3-mini '{"action": "probe"}'
```

Normalize text via Rust `zyphra_textnorm` (no model weights required):
```powershell
.\.venv\Scripts\python.exe -m engine.orchestration.skill_exec zonos3-mini '{"action": "textnorm", "text": "Meet at 3:30 PM for $42.50.", "language": "en_us"}'
```

Synthesize via `VoiceEngine` (prefers live `/v2/generate` server at `ZONOS3_SERVER_URL`, then GGML CLI if built, then Python 3.12 reference runtime; falls back cleanly if weights/server are absent):
```python
from pathlib import Path
from engine.voice.engine import VoiceEngine

eng = VoiceEngine()
eng.synthesize_segment(
    text="Welcome to VersaPyx Studio.",
    out_wav=Path("outputs/zonos3_test.wav"),
    provider="zonos3-mini",
    language="en",
)
```

## Mandatory Voice Cloning Gate
- Any synthesis call passing `speaker_ref_wav` **must** pass `consent_verified=True` (enforced by both `VoiceEngine.synthesize_segment()` and `integrations.py.zonos3_client`).
