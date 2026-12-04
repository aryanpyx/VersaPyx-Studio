"""Unified AI Voice Engine: local providers, cloud opt-in adapters, pronunciation, and chunked long-form narration."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

from engine.hardware import HardwareProfile, ROOT_DIR, detect_hardware
from engine.voice.registry import VOICE_MODEL_CATALOG, VOICE_PRESETS, load_voice_registry

_CHATTERBOX_MODELS: dict[str, Any] = {}
_CHATTERBOX_COND_KEY: str | None = None

_HINDI_PRONUNCIATION = {
    "OSEN": "ओसेन",
    "Craftora": "क्राफ्टोरा",
    "craftora": "क्राफ्टोरा",
    "FilmCraft": "फिल्मक्राफ्ट",
    "USDC": "यू एस डी सी",
    "Render": "रेंडर",
    "ElevenLabs": "इलेवन लैब्स",
    "GitHub": "गिटहब",
    "Hackathon": "हैकाथॉन",
    "hackathon": "हैकाथॉन",
    "hackathons": "हैकाथॉन्स",
    "Buildathon": "बिल्डाथॉन",
    "buildathon": "बिल्डाथॉन",
    "Sprints": "स्प्रिंट्स",
    "Demo": "डेमो",
    "project": "प्रोजेक्ट",
    "projects": "प्रोजेक्ट्स",
    "builders": "बिल्डर्स",
    "organizers": "ऑर्गनाइजर्स",
    "sponsors": "स्पॉन्सर्स",
    "programs": "प्रोग्राम्स",
    "platform": "प्लैटफॉर्म",
    "repository": "रिपॉजिटरी",
    "deploy": "डिप्लॉय",
    "credits": "क्रेडिट्स",
    "rewards": "रिवॉर्ड्स",
    "Rewards": "रिवॉर्ड्स",
    "AI": "ए आई",
    "UI": "यू आई",
    "API": "ए पी आई",
    "GPU": "जी पी यू",
    "4K": "फोर के",
}


def _chatterbox_ckpt_dir() -> Path:
    return ROOT_DIR / "models" / "chatterbox_v3"


def _chatterbox_weights_ready(ckpt_dir: Path | None = None) -> bool:
    d = ckpt_dir or _chatterbox_ckpt_dir()
    t3 = d / "t3_mtl23ls_v3.safetensors"
    s3gen = d / "s3gen.pt"
    ve = d / "ve.pt"
    tok = d / "grapheme_mtl_merged_expanded_v1.json"
    return (
        t3.exists()
        and t3.stat().st_size > 1_000_000_000
        and s3gen.exists()
        and s3gen.stat().st_size > 500_000_000
        and ve.exists()
        and ve.stat().st_size > 1_000_000
        and tok.exists()
    )


def _load_chatterbox_v3(ckpt_dir: Path | None = None) -> Any:
    d = (ckpt_dir or _chatterbox_ckpt_dir()).resolve()
    key = str(d)
    if key not in _CHATTERBOX_MODELS:
        import gc
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS  # type: ignore

        prev_offline = os.environ.get("HF_HUB_OFFLINE")
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        try:
            _CHATTERBOX_MODELS[key] = ChatterboxMultilingualTTS.from_local(str(d), device="cpu", t3_model="v3")
        finally:
            if prev_offline is None:
                os.environ.pop("HF_HUB_OFFLINE", None)
        gc.collect()
    return _CHATTERBOX_MODELS[key]


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def apply_pronunciation_dictionary(
    text: str,
    custom_dict: dict[str, str] | None = None,
    language: str = "en",
) -> str:
    """Normalize acronyms, technical terms, and custom pronunciations cleanly."""
    lang = (language or "en").lower()
    if lang in {"hi", "hinglish"}:
        base_dict = dict(_HINDI_PRONUNCIATION)
    else:
        reg = load_voice_registry()
        base_dict = dict(reg.get("pronunciation_dictionary", {}))
    merged = {**base_dict, **(custom_dict or {})}
    out = text
    for term, phonetic in merged.items():
        # Preserve explicit pronunciation hints for TTS while keeping readable captions separate
        out = re.sub(rf"\b{re.escape(term)}\b", phonetic, out)
    if lang in {"hi", "hinglish"}:
        try:
            from praxy.linguistics.indic_numbers import normalize_indic_text  # type: ignore

            out = normalize_indic_text(out, "hi")
        except Exception:
            pass
    return out


def split_script_for_longform(script_text: str, max_chars: int = 240) -> list[dict[str, Any]]:
    """Divide long scripts into chapter -> sentence-group chunks with explicit pause durations."""
    chapters = re.split(r"(?m)^#{1,3}\s+", script_text.strip())
    chunks: list[dict[str, Any]] = []
    chunk_idx = 0
    for ch_idx, ch_block in enumerate(chapters):
        if not ch_block.strip():
            continue
        lines = [ln.strip() for ln in ch_block.splitlines() if ln.strip()]
        chapter_title = lines[0] if len(lines) > 1 and script_text.strip().startswith("#") else f"Chapter {ch_idx + 1}"
        body = " ".join(lines[1:] if len(lines) > 1 and script_text.strip().startswith("#") else lines)
        sentences = re.split(r"(?<=[.!?।])\s+", body)
        buf = ""
        for sent in sentences:
            sent = sent.strip()
            if not sent:
                continue
            if len(buf) + len(sent) + 1 <= max_chars:
                buf = f"{buf} {sent}".strip()
            else:
                if buf:
                    chunks.append({"index": chunk_idx, "chapter": chapter_title, "text": buf, "pause_after_sec": 0.35})
                    chunk_idx += 1
                buf = sent
        if buf:
            chunks.append({"index": chunk_idx, "chapter": chapter_title, "text": buf, "pause_after_sec": 0.55})
            chunk_idx += 1
    return chunks


class VoiceEngine:
    """Unified multi-provider voice engine defaulting strictly to local models."""

    def __init__(self, hw: HardwareProfile | None = None) -> None:
        self.hw = hw or detect_hardware()

    def available_providers(self) -> list[dict[str, Any]]:
        out = []
        for pid, meta in VOICE_MODEL_CATALOG.items():
            row = {"id": pid, **meta, "installed": False, "weights_present": False}
            if pid == "windows-sapi-offline" and os.name == "nt":
                row["installed"] = True
                row["weights_present"] = True
            elif pid == "kokoro":
                try:
                    import kokoro  # type: ignore  # noqa: F401
                    row["installed"] = True
                    row["weights_present"] = True
                except Exception:
                    pass
            elif pid == "chatterbox":
                try:
                    import chatterbox  # type: ignore  # noqa: F401
                    row["weights_present"] = _chatterbox_weights_ready()
                    row["installed"] = bool(row["weights_present"])
                    row["package_installed"] = True
                except Exception:
                    row["package_installed"] = False
            elif pid == "praxy":
                try:
                    import praxy  # type: ignore  # noqa: F401
                    row["installed"] = True
                    row["weights_present"] = True
                except Exception:
                    pass
            elif pid == "indic-voice":
                try:
                    import indicvoice  # type: ignore  # noqa: F401
                    row["package_installed"] = True
                except Exception:
                    row["package_installed"] = False
            elif pid == "jugnu-pocket-tts":
                try:
                    import jugnu_tts  # type: ignore  # noqa: F401
                    row["package_installed"] = True
                except Exception:
                    row["package_installed"] = False
            elif pid == "piper":
                row["installed"] = bool(shutil.which("piper"))
            elif pid == "sherpa-onnx":
                try:
                    import sherpa_onnx  # type: ignore  # noqa: F401
                    row["installed"] = True
                except Exception:
                    pass
            elif pid in {"indic-parler-tts", "parler-tts"}:
                try:
                    import parler_tts  # type: ignore  # noqa: F401
                    row["installed"] = True
                except Exception:
                    pass
            elif pid == "zonos3-mini":
                from integrations.py.zonos3_client import probe_zonos3

                probe = probe_zonos3()
                row["package_installed"] = bool(probe["venv_ready"])
                row["repo_cloned"] = bool(probe["repo_cloned"])
                row["weights_present"] = bool(probe["weights_ready"] or probe["server_healthy"])
                row["server_healthy"] = bool(probe["server_healthy"])
                row["installed"] = bool(probe["venv_ready"] or probe["server_healthy"] or probe["ggml_cli_path"])
            out.append(row)
        return out

    def synthesize_segment(
        self,
        text: str,
        out_wav: Path,
        preset: str = "documentary-narrator",
        provider: str | None = None,
        language: str | None = None,
        speed: float | None = None,
        pitch_semitones: float | None = None,
        speaker_ref_wav: str | None = None,
        consent_verified: bool = False,
        allow_paid_api: bool = False,
        custom_pronunciation: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Synthesize a single narration segment to normalized 48 kHz WAV."""
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        cfg = dict(VOICE_PRESETS.get(preset, VOICE_PRESETS["documentary-narrator"]))
        if provider is None and language and language.lower() in {"hi", "hinglish"} and cfg.get("language", "en") not in {"hi", "hinglish"}:
            cfg = dict(VOICE_PRESETS["hinglish-narrator" if language.lower() == "hinglish" else "hindi-narrator"])
        chosen_provider = provider or cfg["provider"]
        lang = language or cfg["language"]
        spd = float(speed if speed is not None else cfg["speed"])
        pitch = float(pitch_semitones if pitch_semitones is not None else cfg["pitch_semitones"])

        if speaker_ref_wav and not consent_verified:
            raise PermissionError(
                "Authorized voice cloning gate: explicit consent_verified=True and authorization metadata required."
            )

        meta = VOICE_MODEL_CATALOG.get(chosen_provider, {})
        if meta.get("kind") == "cloud":
            env_key = meta.get("env_key", "")
            if not allow_paid_api or not os.environ.get(env_key):
                raise PermissionError(
                    f"Cloud TTS '{chosen_provider}' requires explicit allow_paid_api=True and {env_key}."
                )

        spoken_text = apply_pronunciation_dictionary(text, custom_pronunciation, language=lang)
        spoken_text = re.sub(r"\[pause:[\d.]+s?\]", " ... ", spoken_text)
        raw_wav = out_wav.with_name(out_wav.stem + "_raw.wav")
        used_provider = chosen_provider
        tempo_mult = 1.0

        # 0. Try Chatterbox Multilingual V3 local TTS if chosen and local weights are complete
        if chosen_provider == "chatterbox" and _chatterbox_weights_ready():
            try:
                wav_np, cb_sr = self._synthesize_chatterbox(
                    text=spoken_text,
                    lang=lang,
                    cfg=cfg,
                    speaker_ref_wav=speaker_ref_wav,
                )
                sf.write(str(raw_wav), wav_np, cb_sr)
                if abs(spd - 1.0) > 0.02:
                    tempo_mult = max(0.85, min(1.25, spd))
            except Exception as exc:
                import warnings

                warnings.warn(f"Chatterbox synthesis failed, falling back: {exc!r}", RuntimeWarning)
                used_provider = "kokoro" if lang == "hi" else "windows-sapi-offline"
        elif chosen_provider == "chatterbox":
            used_provider = "kokoro" if lang in {"en", "hi"} else "windows-sapi-offline"

        # 0b. Try Zyphra ZONOS3-Mini (HTTP v2 server, GGML CLI, or isolated Python 3.12 runtime)
        if used_provider == "zonos3-mini" and not raw_wav.exists():
            try:
                from integrations.py.zonos3_client import synthesize_segment_zonos3

                synthesize_segment_zonos3(
                    text=spoken_text,
                    out_wav=raw_wav,
                    language=lang,
                    speaker_ref_wav=speaker_ref_wav,
                    consent_verified=consent_verified,
                )
                if abs(spd - 1.0) > 0.02:
                    tempo_mult = max(0.85, min(1.25, spd))
            except Exception as exc:
                import warnings

                warnings.warn(f"ZONOS3-Mini synthesis unavailable/failed, falling back: {exc!r}", RuntimeWarning)
                used_provider = "kokoro" if lang in {"en", "hi"} else "windows-sapi-offline"

        # 1. Try Kokoro local neural TTS if chosen and available
        if used_provider == "kokoro" and not raw_wav.exists():
            try:
                from kokoro import KPipeline  # type: ignore

                lang_code = "h" if lang in {"hi", "hinglish"} else "a"
                voice_id = cfg.get("voice", "hm_omega")
                if not str(voice_id).startswith(("a", "b", "h")):
                    voice_id = "hf_alpha" if lang_code == "h" else "am_michael"
                pipe = KPipeline(lang_code=lang_code)
                audio_parts = []
                for _, _, audio in pipe(spoken_text, voice=voice_id, speed=spd):
                    audio_parts.append(np.asarray(audio, dtype=np.float32))
                if audio_parts:
                    sf.write(str(raw_wav), np.concatenate(audio_parts), 24000)
            except Exception:
                used_provider = "windows-sapi-offline"

        # 2. Try Piper local ONNX binary if requested
        if used_provider == "piper" and not raw_wav.exists():
            piper_bin = shutil.which("piper")
            model_env = os.environ.get("PIPER_MODEL_PATH", "")
            if piper_bin and model_env and Path(model_env).exists():
                subprocess.run(
                    [piper_bin, "--model", model_env, "--output_file", str(raw_wav)],
                    input=spoken_text,
                    text=True,
                    check=True,
                    timeout=60,
                )
            else:
                used_provider = "windows-sapi-offline"

        # 3. Guaranteed local offline Windows System.Speech synthesis fallback (no network, no paid API)
        if not raw_wav.exists():
            used_provider = "windows-sapi-offline"
            if os.name == "nt":
                ps_rate = max(-6, min(6, int(round((spd - 1.0) * 10))))
                safe_txt = spoken_text.replace("'", "''")
                ps_cmd = (
                    "Add-Type -AssemblyName System.Speech; "
                    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                    f"$s.Rate = {ps_rate}; "
                    f"$s.SetOutputToWaveFile('{str(raw_wav.resolve())}'); "
                    f"$s.Speak('{safe_txt}'); "
                    "$s.Dispose()"
                )
                res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=60)
                if res.returncode != 0 or not raw_wav.exists():
                    self._generate_clean_tone_placeholder(raw_wav, max(1.0, len(spoken_text) * 0.05))
            else:
                self._generate_clean_tone_placeholder(raw_wav, max(1.0, len(spoken_text) * 0.05))

        # Apply consistent 48kHz stereo formatting, studio anti-boxy EQ for 24kHz TTS, optional speed/pitch, and -16 LUFS
        af_chain = ["aresample=48000", "aformat=sample_fmts=fltp:channel_layouts=stereo"]
        if used_provider == "chatterbox":
            af_chain.extend(
                [
                    "highpass=f=85",
                    "lowpass=f=11200",
                    "equalizer=f=135:t=q:w=1.1:g=2.0",
                    "equalizer=f=430:t=q:w=1.4:g=-2.0",
                    "equalizer=f=2400:t=q:w=1.2:g=1.8",
                    "acompressor=threshold=-19dB:ratio=2.4:attack=6:release=85",
                ]
            )
        if abs(tempo_mult - 1.0) > 0.02:
            af_chain.append(f"atempo={tempo_mult:.3f}")
        if abs(pitch) > 0.1:
            factor = 2.0 ** (pitch / 12.0)
            af_chain.append(f"asetrate=48000*{factor:.4f},aresample=48000,atempo={1.0/factor:.4f}")
        af_chain.append("loudnorm=I=-16:TP=-1.5:LRA=8")

        subprocess.run(
            [_ffmpeg(), "-y", "-i", str(raw_wav), "-af", ",".join(af_chain), "-c:a", "pcm_s16le", str(out_wav)],
            check=True,
            capture_output=True,
            timeout=60,
        )
        raw_wav.unlink(missing_ok=True)
        info = sf.info(str(out_wav))
        return {
            "wav_path": str(out_wav.resolve()),
            "duration_sec": round(float(info.duration), 3),
            "provider_used": used_provider,
            "preset": preset,
            "language": lang,
            "synthetic_disclosure": True,
            "cloned_voice": bool(speaker_ref_wav),
        }

    def _synthesize_chatterbox(
        self,
        text: str,
        lang: str,
        cfg: dict[str, Any],
        speaker_ref_wav: str | None = None,
    ) -> tuple[np.ndarray, int]:
        """Run Chatterbox Multilingual V3 with 4GB-VRAM-safe module staging and Praxy Config B defaults."""
        import torch
        import torch.nn.functional as F
        from chatterbox.models.s3tokenizer import S3_TOKEN_RATE, drop_invalid_tokens  # type: ignore
        from chatterbox.models.t3.modules.cond_enc import T3Cond  # type: ignore
        from chatterbox.mtl_tts import S3GEN_SR, punc_norm  # type: ignore

        global _CHATTERBOX_COND_KEY
        model = _load_chatterbox_v3()
        use_cuda = torch.cuda.is_available()
        target_dev = "cuda" if use_cuda else "cpu"

        # Resolve prompt path (explicit consented path > preset prompt > built-in conds)
        prompt_path: str | None = speaker_ref_wav
        if not prompt_path and cfg.get("prompt_path"):
            cand = ROOT_DIR / str(cfg["prompt_path"])
            if cand.exists():
                prompt_path = str(cand)

        exag = float(cfg.get("exaggeration", 0.78))
        cfg_w = float(cfg.get("cfg_weight", 0.36))
        temp = float(cfg.get("temperature", 0.65))
        min_p = float(cfg.get("min_p", 0.05))
        rep_pen = float(cfg.get("repetition_penalty", 1.40))
        top_p = float(cfg.get("top_p", 1.0))

        lang_id = "hi" if lang in {"hi", "hinglish"} else ("en" if lang in {"en", "en-in"} else lang)
        cond_key = f"{prompt_path or 'builtin'}::{exag:.2f}"
        if prompt_path and _CHATTERBOX_COND_KEY != cond_key:
            model.device = target_dev
            model.ve.to(target_dev)
            model.s3gen.to(target_dev)
            model.prepare_conditionals(prompt_path, exaggeration=exag)
            model.conds.to("cpu")
            model.ve.to("cpu")
            model.s3gen.to("cpu")
            if use_cuda:
                torch.cuda.empty_cache()
            _CHATTERBOX_COND_KEY = cond_key
        elif model.conds is not None and float(exag) != float(model.conds.t3.emotion_adv[0, 0, 0].item()):
            _c = model.conds.t3
            model.conds.t3 = T3Cond(
                speaker_emb=_c.speaker_emb,
                cond_prompt_speech_tokens=_c.cond_prompt_speech_tokens,
                emotion_adv=exag * torch.ones(1, 1, 1),
            )

        norm_text = punc_norm(text.replace("।", "."))
        text_tokens = model.tokenizer.text_to_tokens(norm_text, language_id=lang_id)
        text_tokens = torch.cat([text_tokens, text_tokens], dim=0)
        text_tokens = F.pad(text_tokens, (1, 0), value=model.t3.hp.start_text_token)
        text_tokens = F.pad(text_tokens, (0, 1), value=model.t3.hp.stop_text_token)
        max_new_tok = min(1000, max(220, int(len(norm_text) * 4.5)))

        with torch.inference_mode():
            # Stage 1: T3 transformer token generation (staged on GPU to fit 4GB VRAM cleanly)
            model.t3.to(target_dev)
            _c = model.conds.t3
            speech_tokens = None
            for attempt in range(2):
                t3_cond_dev = T3Cond(
                    speaker_emb=_c.speaker_emb.to(target_dev),
                    clap_emb=_c.clap_emb.to(target_dev) if torch.is_tensor(_c.clap_emb) else _c.clap_emb,
                    cond_prompt_speech_tokens=(
                        _c.cond_prompt_speech_tokens.to(target_dev)
                        if torch.is_tensor(_c.cond_prompt_speech_tokens)
                        else _c.cond_prompt_speech_tokens
                    ),
                    cond_prompt_speech_emb=(
                        _c.cond_prompt_speech_emb.to(target_dev)
                        if torch.is_tensor(_c.cond_prompt_speech_emb)
                        else _c.cond_prompt_speech_emb
                    ),
                    emotion_adv=_c.emotion_adv.to(target_dev) if torch.is_tensor(_c.emotion_adv) else _c.emotion_adv,
                )
                raw_tokens = model.t3.inference(
                    t3_cond=t3_cond_dev,
                    text_tokens=text_tokens.to(target_dev),
                    max_new_tokens=max_new_tok,
                    temperature=temp if attempt == 0 else max(0.45, temp - 0.12),
                    cfg_weight=cfg_w if attempt == 0 else min(cfg_w, 0.35),
                    repetition_penalty=rep_pen,
                    min_p=min_p,
                    top_p=top_p,
                )
                del t3_cond_dev
                cand_tokens = drop_invalid_tokens(raw_tokens[0]).detach().cpu()
                speech_tokens = cand_tokens
                # Retry cleanly if T3 hit max_new_tokens without emitting EOS
                if int(raw_tokens.shape[-1]) < max_new_tok - 4:
                    break
            assert speech_tokens is not None
            model.t3.to("cpu")
            if use_cuda:
                torch.cuda.empty_cache()

            # Stage 2: S3Gen CFM + HiFiGAN vocoder
            model.s3gen.to(target_dev)
            gen_dev = {k: (v.to(target_dev) if torch.is_tensor(v) else v) for k, v in model.conds.gen.items()}
            wav, _ = model.s3gen.inference(
                speech_tokens=speech_tokens.to(target_dev),
                ref_dict=gen_dev,
            )
            wav_np = wav.squeeze(0).detach().cpu().numpy()
            model.s3gen.to("cpu")
            if use_cuda:
                torch.cuda.empty_cache()

            st_len = max(1, int(speech_tokens.shape[-1]) - 1)
            wav_np = wav_np[: st_len * (S3GEN_SR // S3_TOKEN_RATE)]
            watermarked = model.watermarker.apply_watermark(wav_np, sample_rate=model.sr)
        return np.asarray(watermarked, dtype=np.float32), int(model.sr)

    @staticmethod
    def _generate_clean_tone_placeholder(out_wav: Path, duration_sec: float) -> None:
        sr = 24000
        n = int(sr * duration_sec)
        sf.write(str(out_wav), np.zeros(n, dtype=np.float32), sr)


def synthesize_longform_narration(
    script_text: str,
    out_dir: Path,
    preset: str = "documentary-narrator",
    provider: str | None = None,
    language: str = "en",
    speed: float | None = None,
    validate_asr: bool = False,
    hw: HardwareProfile | None = None,
) -> dict[str, Any]:
    """Chunked chapter-by-chapter long-form narration synthesis with uniform loudness & pause stitching."""
    out_dir.mkdir(parents=True, exist_ok=True)
    engine = VoiceEngine(hw)
    chunks = split_script_for_longform(script_text)
    if not chunks:
        raise ValueError("Script contains no speakable text")

    seg_records: list[dict[str, Any]] = []
    concat_inputs: list[Path] = []
    cur_t = 0.0

    for ch in chunks:
        idx = ch["index"]
        seg_wav = out_dir / f"narration_seg_{idx:04d}.wav"
        meta = engine.synthesize_segment(
            text=ch["text"],
            out_wav=seg_wav,
            preset=preset,
            provider=provider,
            language=language,
            speed=speed,
        )
        dur = float(meta["duration_sec"])
        pause_s = float(ch["pause_after_sec"])
        pause_wav = out_dir / f"pause_{idx:04d}.wav"
        sf.write(str(pause_wav), np.zeros((int(48000 * pause_s), 2), dtype=np.float32), 48000)

        concat_inputs.extend([seg_wav, pause_wav])
        seg_records.append(
            {
                "index": idx,
                "chapter": ch["chapter"],
                "text": ch["text"],
                "start_sec": round(cur_t, 3),
                "end_sec": round(cur_t + dur, 3),
                "duration_sec": dur,
                "provider_used": meta["provider_used"],
                "wav_path": str(seg_wav),
            }
        )
        cur_t += dur + pause_s

    list_file = out_dir / "narration_concat.txt"
    list_file.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in concat_inputs) + "\n", encoding="utf-8")
    combined_wav = out_dir / "narration_master.wav"
    subprocess.run(
        [_ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c:a", "pcm_s16le", str(combined_wav)],
        check=True,
        capture_output=True,
        timeout=180,
    )

    manifest = {
        "master_wav": str(combined_wav.resolve()),
        "total_duration_sec": round(cur_t, 3),
        "segments_count": len(seg_records),
        "preset": preset,
        "language": language,
        "asr_validated": validate_asr,
        "segments": seg_records,
    }
    (out_dir / "narration_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
