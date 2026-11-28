"""Build beat-accurate voiceover, UI/transition SFX, mastered CC0 score, and WhisperX captions for Craftora."""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.hardware import ROOT_DIR
from engine.voice.engine import VoiceEngine

SR = 48000
PROJ_DIR = ROOT_DIR / "projects" / "craftora_marketing"
AUDIO_DIR = PROJ_DIR / "audio"
ASSETS_DIR = PROJ_DIR / "assets"

BEATS = [
    {
        "id": "beat_01_hook",
        "lead_in_sec": 0.45,
        "tail_pad_sec": 0.65,
        "tts": "Most hackathons end Monday with a forgotten repo. Meet Craf-tora.",
        "display": "Most hackathons end Monday with a forgotten repo. Meet Craftora.",
    },
    {
        "id": "beat_02_scale",
        "lead_in_sec": 0.35,
        "tail_pad_sec": 0.65,
        "tts": "India's home for funded sprints and hackathons, with sixty-eight lakh rupees in live prize pools and over three thousand four hundred builders.",
        "display": "India's home for funded sprints and hackathons, with 68L+ in live prize pools and 3,450+ builders.",
    },
    {
        "id": "beat_03_squads_projects",
        "lead_in_sec": 0.35,
        "tail_pad_sec": 0.65,
        "tts": "Form your squad, get approved on one page, and publish live projects with credit that stays discoverable after demo day.",
        "display": "Form your squad, get approved on one page, and publish live projects that stay discoverable.",
    },
    {
        "id": "beat_04_rail",
        "lead_in_sec": 0.35,
        "tail_pad_sec": 0.70,
        "tts": "Every programme runs on one transparent rail: enroll, build, submit, get judged, and get paid stage by stage.",
        "display": "Every programme runs on one transparent rail: enroll, build, submit, get judged, and get paid.",
    },
    {
        "id": "beat_05_payouts_verify",
        "lead_in_sec": 0.35,
        "tail_pad_sec": 0.70,
        "tts": "Funded pools lock upfront in you-ess-dee-see, rupees, or credits, paired with verifiable credentials for your profile.",
        "display": "Funded pools lock upfront in USDC, INR, or credits, paired with verifiable credentials.",
    },
    {
        "id": "beat_06_formats_community",
        "lead_in_sec": 0.35,
        "tail_pad_sec": 0.65,
        "tts": "Choose multi-week funded sprints or forty-eight-hour hackathons, powered by oh-sen across campuses nationwide.",
        "display": "Choose multi-week funded sprints or 48-hour hackathons, powered by OSEN nationwide.",
    },
    {
        "id": "beat_07_cta",
        "lead_in_sec": 0.35,
        "tail_pad_sec": 1.45,
        "tts": "Find your next build, or host on Craf-tora. Start shipping at craf-tora dot tech.",
        "display": "Find your next build, or host on Craftora. Start shipping at craftora.tech.",
    },
]


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def _resample(arr: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr:
        return arr.astype(np.float32)
    n_dst = max(1, int(round(len(arr) * dst_sr / src_sr)))
    x_old = np.linspace(0.0, 1.0, len(arr), endpoint=False)
    x_new = np.linspace(0.0, 1.0, n_dst, endpoint=False)
    return np.interp(x_new, x_old, arr).astype(np.float32)


def _trim_silence(arr: np.ndarray, sr: int, thresh: float = 0.012) -> np.ndarray:
    mag = np.abs(arr)
    above = np.where(mag > thresh)[0]
    if len(above) == 0:
        return arr
    pad = int(0.04 * sr)
    s = max(0, int(above[0]) - pad)
    e = min(len(arr), int(above[-1]) + pad)
    return arr[s:e]


def _synth_music_bed(duration_sec: float, bpm: float = 124.0) -> tuple[np.ndarray, list[float]]:
    """Synthesize a crisp, modern CC0 electronic promo bed in F minor / Ab major (no clipping, natural outro decay)."""
    n = int(round(duration_sec * SR))
    t = np.arange(n, dtype=np.float64) / SR
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0

    # Warm sub-bass + fifth chord progression (Fm -> Db -> Ab -> Eb)
    roots = [87.31, 69.30, 103.83, 77.78]
    chord_notes = [
        [174.61, 207.65, 261.63, 349.23],
        [138.59, 174.61, 207.65, 349.23],
        [207.65, 261.63, 311.13, 415.30],
        [155.56, 196.00, 233.08, 311.13],
    ]

    bar_idx = (t // bar_sec).astype(int) % 4
    beat_pos = (t % beat_sec) / beat_sec
    eighth_pos = (t % (beat_sec / 2.0)) / (beat_sec / 2.0)

    # Warm pad shimmer
    pad = np.zeros(n, dtype=np.float64)
    for b_i, notes in enumerate(chord_notes):
        m = (bar_idx == b_i)
        if np.any(m):
            chord_wave = sum(0.055 * np.sin(2 * np.pi * f * t[m]) for f in notes)
            pad[m] = chord_wave

    # Plucky eighth-note tech arp alternating across chord tones
    arp = np.zeros(n, dtype=np.float64)
    step_idx = (t // (beat_sec / 2.0)).astype(int) % 8
    for b_i, notes in enumerate(chord_notes):
        for s_i in range(8):
            m = (bar_idx == b_i) & (step_idx == s_i)
            if np.any(m):
                freq = notes[s_i % len(notes)] * (2.0 if s_i >= 4 else 1.0)
                env = np.exp(-eighth_pos[m] * 7.5)
                arp[m] = 0.08 * np.sin(2 * np.pi * freq * t[m]) * env

    # Sub kick punch every quarter beat + gentle crisp closed hat on off-beats
    kick_env = np.exp(-beat_pos * 14.0)
    kick_f = 54.0 + 95.0 * np.exp(-beat_pos * 32.0)
    kick = 0.16 * np.sin(2 * np.pi * kick_f * t) * kick_env

    # Soft bass pulse ducked subtly by kick
    bass = np.zeros(n, dtype=np.float64)
    for b_i, rf in enumerate(roots):
        m = (bar_idx == b_i)
        if np.any(m):
            sidechain = np.minimum(1.0, beat_pos[m] * 3.5)
            bass[m] = 0.11 * np.sin(2 * np.pi * rf * t[m]) * sidechain

    offbeat = ((t + beat_sec / 2.0) % beat_sec) / beat_sec
    rng = np.random.default_rng(2026)
    noise = rng.normal(0.0, 1.0, n)
    # Highpass shimmer for subtle crisp hat
    hat_noise = np.diff(noise, prepend=noise[0]) * 0.5
    hat = 0.032 * hat_noise * np.exp(-offbeat * 26.0)

    # Smooth fade-in and natural 1.4s ring-out tail
    fade_in = np.minimum(1.0, t / 0.4)
    tail_start = max(0.0, duration_sec - 1.35)
    fade_out = np.where(t > tail_start, np.clip((duration_sec - t) / 1.35, 0.0, 1.0) ** 1.4, 1.0)

    # Lower kick/hat gently in last 1.35s so the final chord rings cleanly
    groove_mult = np.where(t > tail_start, 0.25, 1.0)
    mix = (pad + arp * groove_mult + (kick + bass + hat) * groove_mult) * fade_in * fade_out
    beat_times = [round(k * beat_sec, 3) for k in range(int(duration_sec / beat_sec) + 1)]
    return np.clip(mix, -0.85, 0.85).astype(np.float32), beat_times


def _add_sfx_click(buf: np.ndarray, time_sec: float, gain: float = 0.26, pitch_hz: float = 1320.0) -> None:
    idx0 = int(round(time_sec * SR))
    dur_n = int(0.045 * SR)
    if idx0 < 0 or idx0 + dur_n >= len(buf):
        return
    t = np.arange(dur_n, dtype=np.float64) / SR
    sig = gain * (np.sin(2 * np.pi * pitch_hz * t) * 0.6 + np.sin(2 * np.pi * pitch_hz * 1.5 * t) * 0.4) * np.exp(-t * 95.0)
    buf[idx0 : idx0 + dur_n] += sig.astype(np.float32)


def _add_sfx_whoosh(buf: np.ndarray, time_sec: float, gain: float = 0.14) -> None:
    idx0 = max(0, int(round((time_sec - 0.14) * SR)))
    dur_n = int(0.26 * SR)
    if idx0 + dur_n >= len(buf):
        return
    t = np.arange(dur_n, dtype=np.float64) / SR
    rng = np.random.default_rng(idx0 + 7)
    raw = rng.normal(0.0, 1.0, dur_n)
    # Soft filtered sweep
    smooth = np.convolve(raw, np.ones(18) / 18.0, mode="same")
    env = np.sin(np.pi * t / 0.26) ** 1.6
    tone = 0.25 * np.sin(2 * np.pi * (160 + 260 * (t / 0.26)) * t)
    buf[idx0 : idx0 + dur_n] += (gain * (smooth * 0.7 + tone) * env).astype(np.float32)


def _add_sfx_chime(buf: np.ndarray, time_sec: float, gain: float = 0.20) -> None:
    idx0 = int(round(time_sec * SR))
    dur_n = int(0.45 * SR)
    if idx0 < 0 or idx0 + dur_n >= len(buf):
        return
    t = np.arange(dur_n, dtype=np.float64) / SR
    sig = gain * (
        0.5 * np.sin(2 * np.pi * 659.25 * t)
        + 0.35 * np.sin(2 * np.pi * 830.61 * t)
        + 0.3 * np.sin(2 * np.pi * 1046.50 * t)
    ) * np.exp(-t * 7.5)
    buf[idx0 : idx0 + dur_n] += sig.astype(np.float32)


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    vo_eng = VoiceEngine()

    cur_sec = 0.0
    beat_timings: list[dict] = []
    segment_audio: list[tuple[float, np.ndarray, str]] = []

    for b in BEATS:
        wav_p = AUDIO_DIR / f"{b['id']}.wav"
        res = vo_eng.synthesize_segment(
            b["tts"],
            wav_p,
            preset="tech-explainer",
            language="en",
            custom_pronunciation={"Craftora": "craf-tora", "craftora": "craf-tora", "USDC": "you-ess-dee-see"},
        )
        data, orig_sr = sf.read(str(wav_p), dtype="float32")
        if data.ndim > 1:
            data = data.mean(axis=1)
        data = _trim_silence(_resample(data, orig_sr, SR), SR)
        vo_dur = len(data) / SR

        beat_start = round(cur_sec, 3)
        vo_start = round(cur_sec + b["lead_in_sec"], 3)
        beat_dur = round(b["lead_in_sec"] + vo_dur + b["tail_pad_sec"], 3)
        # Snap beat duration to crisp 30fps frame boundary
        frames = max(60, int(round(beat_dur * 30.0)))
        beat_dur = round(frames / 30.0, 3)

        beat_timings.append(
            {
                "id": b["id"],
                "start_sec": beat_start,
                "duration_sec": beat_dur,
                "start_frame": int(round(beat_start * 30)),
                "duration_frames": frames,
                "vo_start_sec": vo_start,
                "vo_end_sec": round(vo_start + vo_dur, 3),
                "display_text": b["display"],
                "tts_provider": res.get("provider", "kokoro"),
            }
        )
        segment_audio.append((vo_start, data, b["display"]))
        cur_sec = round(beat_start + beat_dur, 3)

    total_duration = round(cur_sec, 3)
    total_frames = int(round(total_duration * 30))

    # Build full VO stem
    n_total = int(math.ceil(total_duration * SR))
    vo_track = np.zeros(n_total, dtype=np.float32)
    for st, arr, _ in segment_audio:
        i0 = int(round(st * SR))
        i1 = min(n_total, i0 + len(arr))
        vo_track[i0:i1] += arr[: i1 - i0]

    # Normalize VO peaks cleanly before mix
    peak_vo = float(np.max(np.abs(vo_track)) or 1.0)
    vo_track = (vo_track / peak_vo) * 0.78
    vo_master_wav = AUDIO_DIR / "craftora_vo_master.wav"
    sf.write(str(vo_master_wav), vo_track, SR)

    # Build Music + SFX stems
    music_arr, beat_times = _synth_music_bed(total_duration, bpm=124.0)
    music_wav = AUDIO_DIR / "craftora_music_bed.wav"
    sf.write(str(music_wav), np.stack([music_arr, music_arr], axis=-1), SR)

    sfx_buf = np.zeros(n_total, dtype=np.float32)
    for idx, bt in enumerate(beat_timings):
        if idx > 0:
            _add_sfx_whoosh(sfx_buf, bt["start_sec"], gain=0.14)
        if bt["id"] == "beat_03_squads_projects":
            # Cursor click + project checklist ticks
            _add_sfx_click(sfx_buf, bt["start_sec"] + 1.55, gain=0.22, pitch_hz=1180)
            _add_sfx_click(sfx_buf, bt["start_sec"] + 3.40, gain=0.18, pitch_hz=1440)
            _add_sfx_click(sfx_buf, bt["start_sec"] + 4.10, gain=0.18, pitch_hz=1620)
        elif bt["id"] == "beat_04_rail":
            # 5 checkpoint illuminate ticks + paid resolve chime
            for k in range(5):
                _add_sfx_click(sfx_buf, bt["start_sec"] + 0.65 + k * 0.85, gain=0.16, pitch_hz=880 + k * 140)
            _add_sfx_chime(sfx_buf, bt["start_sec"] + 4.15, gain=0.18)
        elif bt["id"] == "beat_05_payouts_verify":
            _add_sfx_chime(sfx_buf, bt["start_sec"] + 3.60, gain=0.17)
        elif bt["id"] == "beat_07_cta":
            _add_sfx_chime(sfx_buf, bt["start_sec"] + 2.40, gain=0.19)

    sfx_wav = AUDIO_DIR / "craftora_sfx.wav"
    sf.write(str(sfx_wav), np.stack([sfx_buf, sfx_buf], axis=-1), SR)

    # Mix VO + SFX + sidechain-ducked Music -> EBU R128 (-14 LUFS, -1.5 dBTP)
    master_wav = AUDIO_DIR / "craftora_master_audio.wav"
    fc = (
        "[0:a]aresample=48000,highpass=f=75,acompressor=threshold=-20dB:ratio=2.4:attack=5:release=90,asplit[vo_main][vo_sc];"
        "[1:a]aresample=48000,volume=0.42[mus];"
        "[mus][vo_sc]sidechaincompress=threshold=0.015:ratio=5.0:attack=20:release=340[mus_duck];"
        "[2:a]aresample=48000[sfx];"
        "[vo_main][mus_duck][sfx]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=9[out]"
    )
    subprocess.run(
        [
            _ffmpeg(),
            "-y",
            "-i",
            str(vo_master_wav),
            "-i",
            str(music_wav),
            "-i",
            str(sfx_wav),
            "-filter_complex",
            fc,
            "-map",
            "[out]",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(master_wav),
        ],
        check=True,
        capture_output=True,
    )

    # Generate accurate word-timed captions matched per VO segment via WhisperX / fallback
    captions = []
    try:
        import whisperx  # type: ignore
        import torch

        device = "cuda" if torch.cuda.is_available() else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
        model = whisperx.load_model("small", device, compute_type=compute_type, language="en")
        audio_arr = whisperx.load_audio(str(vo_master_wav))
        raw_res = model.transcribe(audio_arr, batch_size=8, language="en")
        align_m, align_meta = whisperx.load_align_model(language_code="en", device=device)
        aligned = whisperx.align(raw_res["segments"], align_m, align_meta, audio_arr, device, return_char_alignments=False)
        for idx, seg in enumerate(aligned.get("segments", []), start=1):
            words = []
            for w in seg.get("words", []):
                tok = str(w.get("word", "")).strip()
                if not tok:
                    continue
                tok = tok.replace("Craf-tora", "Craftora").replace("craf-tora", "craftora").replace("craftora-tora", "craftora").replace("oh-sen", "OSEN")
                clean = tok.lower().strip(",.?!")
                words.append(
                    {
                        "word": tok,
                        "start_sec": round(float(w.get("start", seg["start"])), 3),
                        "end_sec": round(float(w.get("end", seg["end"])), 3),
                        "highlight": clean in {"craftora", "funded", "sprints", "hackathons", "68l+", "squad", "rail", "paid", "verified", "osen", "craftora.tech"},
                    }
                )
            txt = str(seg.get("text", "")).strip()
            # Normalize phonetic spelling back to brand spelling in caption text
            txt = txt.replace("Craf-tora", "Craftora").replace("craf-tora", "craftora").replace("oh-sen", "OSEN").replace("you-ess-dee-see", "USDC")
            captions.append(
                {
                    "index": idx,
                    "start_sec": round(float(seg["start"]), 3),
                    "end_sec": round(float(seg["end"]), 3),
                    "text": txt,
                    "words": words,
                }
            )
    except Exception:
        captions = []

    if not captions:
        for idx, (bt, (_, arr, disp)) in enumerate(zip(beat_timings, segment_audio), start=1):
            st = bt["vo_start_sec"]
            en = bt["vo_end_sec"]
            toks = disp.split()
            dt = (en - st) / max(1, len(toks))
            captions.append(
                {
                    "index": idx,
                    "start_sec": st,
                    "end_sec": en,
                    "text": disp,
                    "words": [
                        {
                            "word": w,
                            "start_sec": round(st + k * dt, 3),
                            "end_sec": round(st + (k + 1) * dt, 3),
                            "highlight": w.lower().strip(",.?!") in {"craftora", "sprints", "hackathons", "paid", "verified", "osen", "craftora.tech"},
                        }
                        for k, w in enumerate(toks)
                    ],
                }
            )

    # Also build SRT / VTT files
    srt_lines = []
    vtt_lines = ["WEBVTT", ""]
    def _ts(sec: float, comma: bool) -> str:
        ms = int(round(max(0.0, sec) * 1000))
        h, rem = divmod(ms, 3600000)
        m, rem = divmod(rem, 60000)
        s, ms_p = divmod(rem, 1000)
        sep = "," if comma else "."
        return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms_p:03d}"

    for c in captions:
        srt_lines.extend([str(c["index"]), f"{_ts(c['start_sec'], True)} --> {_ts(c['end_sec'], True)}", c["text"], ""])
        vtt_lines.extend([f"{_ts(c['start_sec'], False)} --> {_ts(c['end_sec'], False)}", c["text"], ""])

    (PROJ_DIR / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    (PROJ_DIR / "captions.vtt").write_text("\n".join(vtt_lines), encoding="utf-8")
    (PROJ_DIR / "captions.json").write_text(json.dumps(captions, indent=2), encoding="utf-8")

    audio_license = {
        "source": "filmcraft-synthesized-cc0",
        "title": "Craftora Tech Synth Score (124 BPM, F Minor)",
        "creator": "FilmCraft Sound Designer",
        "license": "CC0-1.0",
        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "commercial_ok": True,
        "duration_sec": total_duration,
        "tempo_bpm": 124.0,
        "beat_times_sec": beat_times,
    }
    (PROJ_DIR / "audio_license.json").write_text(json.dumps(audio_license, indent=2), encoding="utf-8")

    timing_manifest = {
        "project_id": "craftora_marketing",
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "duration_sec": total_duration,
        "total_frames": total_frames,
        "masterAudioPath": str(master_wav.resolve()),
        "beats": beat_timings,
        "captions": captions,
        "assets": {
            "event_workshop": str((ASSETS_DIR / "event_photo_2.png").resolve()),
            "event_hackathon": str((ASSETS_DIR / "event_photo_3.png").resolve()),
            "event_demoday": str((ASSETS_DIR / "event_photo_4.png").resolve()),
            "event_meetup": str((ASSETS_DIR / "event_photo_5.png").resolve()),
            "event_awards": str((ASSETS_DIR / "event_photo_6.png").resolve()),
            "hero_illustration": str((ASSETS_DIR / "hero_illustration_raw.png").resolve()),
        },
        "audio_license": audio_license,
    }
    (PROJ_DIR / "craftora_timing.json").write_text(json.dumps(timing_manifest, indent=2), encoding="utf-8")
    print(f"Synthesized Craftora audio ({total_duration:.2f}s, {total_frames} frames, {len(captions)} caption segments)")


if __name__ == "__main__":
    main()
