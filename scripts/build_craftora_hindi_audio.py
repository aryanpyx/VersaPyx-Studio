"""Synthesize Chatterbox Multilingual V3 Hinglish/Hindi narration, real Openverse CC-BY music, SFX & synced captions."""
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
PROJ_DIR = ROOT_DIR / "projects" / "craftora_hindi_marketing"
AUDIO_DIR = PROJ_DIR / "audio"
OPENVERSE_DIR = AUDIO_DIR / "openverse"
OPENVERSE_PRIMARY_ID = "eb4d5218-b1ce-4eb6-8232-6fb356a33dac"   # Path To Victory (Upbeat, Energetic, 98.8s, CC-BY 4.0)
OPENVERSE_FALLBACK_ID = "6124356e-404c-412c-9301-af9bcbce2fe6"  # Hip Hop Beat (133.3s, CC0)
OPENVERSE_MUSIC_MP3 = OPENVERSE_DIR / f"openverse_{OPENVERSE_PRIMARY_ID}.mp3"
OPENVERSE_LICENSE_JSON = OPENVERSE_DIR / f"openverse_{OPENVERSE_PRIMARY_ID}.license.json"
DEFAULT_PROMPT_PATH = AUDIO_DIR / "prompts" / "rasa_hi_m_anchor.wav"
ASSETS_DIR = ROOT_DIR / "projects" / "craftora_marketing" / "assets"

# 10 sequential visual beats decomposed cleanly from the user's exact 5-paragraph script.
# Tight commercial pacing (~92-97s total) with confident Hindi/Hinglish male voice phrasing.
BEATS = [
    {
        "id": "b01_hook",
        "lead_in": 0.22,
        "tail_pad": 0.20,
        "segments": [
            {
                "tts": "हैकाथॉन खत्म होते ही ज्यादातर प्रोजेक्ट्स बस गिटहब रिपॉजिटरी बनकर रह जाते हैं।",
                "cap": "Hackathon खत्म होते ही ज़्यादातर projects बस GitHub repository बनकर रह जाते हैं।",
            }
        ],
    },
    {
        "id": "b02_craftora_hub",
        "lead_in": 0.14,
        "tail_pad": 0.16,
        "segments": [
            {
                "tts": "क्राफ्टोरा इसी चीज को बदल रहा है।",
                "cap": "Craftora इसी चीज़ को बदल रहा है।",
            },
            {
                "tts": "ये इंडिया का बिल्डाथॉन प्लैटफॉर्म है, जहाँ बिल्डर्स, ऑर्गनाइजर्स और स्पॉन्सर्स एक साथ आते हैं।",
                "cap": "ये India का buildathon platform है, जहाँ builders, organizers और sponsors एक साथ आते हैं।",
            },
        ],
    },
    {
        "id": "b03_scale",
        "lead_in": 0.14,
        "tail_pad": 0.18,
        "segments": [
            {
                "tts": "तीन हज़ार पाँच सौ से ज़्यादा बिल्डर्स और चौंतीस प्रोग्राम्स, सब कुछ एक ही जगह।",
                "cap": "3,500 से ज़्यादा builders और 34 programs, सब कुछ एक ही जगह!",
            }
        ],
    },
    {
        "id": "b04_hackathons",
        "lead_in": 0.14,
        "tail_pad": 0.18,
        "segments": [
            {
                "tts": "क्राफ्टोरा पर हैकाथॉन्स चौबीस से अड़तालीस घंटे के होते हैं।",
                "cap": "Craftora पर hackathons 24 से 48 घंटे के होते हैं।",
            },
            {
                "tts": "अपनी टीम बनाओ, एक ही पेज पर अप्रूवल लो,| अपना प्रोजेक्ट सबमिट करो और जजिंग का पूरा प्रॉसेस ट्रांसपेरेंट्ली देखो।",
                "cap": "अपनी team बनाओ, एक ही page पर approval लो, project submit करो और judging transparently देखो।",
            },
        ],
    },
    {
        "id": "b05_live_project",
        "lead_in": 0.14,
        "tail_pad": 0.18,
        "segments": [
            {
                "tts": "सबसे अच्छी बात?| डेमो डे के बाद भी तुम्हारा प्रोजेक्ट लाइव रहता है, तुम्हारी टीम के नाम के साथ।",
                "cap": "सबसे अच्छी बात? Demo day के बाद भी तुम्हारा project live रहता है, तुम्हारी team के नाम के साथ!",
            }
        ],
    },
    {
        "id": "b06_sprints",
        "lead_in": 0.14,
        "tail_pad": 0.16,
        "segments": [
            {
                "tts": "कुछ बड़ा बिल्ड करना है? तो स्प्रिंट्स तुम्हारे लिए हैं।",
                "cap": "कुछ बड़ा build करना है? तो Sprints तुम्हारे लिए हैं!",
            },
            {
                "tts": "ये कई हफ्तों तक चलने वाले फंडेड प्रोग्राम्स हैं,| जहाँ हर स्टेज पर कुछ नया बिल्ड करो,| माइलस्टोन्स पूरे करो और अपनी प्रोग्रेस के हिसाब से रिवॉर्ड्स जीतो।",
                "cap": "कई हफ़्तों के funded programs — हर stage पर build करो, milestones पूरे करो और rewards जीतो।",
            },
        ],
    },
    {
        "id": "b07_rewards",
        "lead_in": 0.14,
        "tail_pad": 0.18,
        "segments": [
            {
                "tts": "रिवॉर्ड्स मिलते हैं यू, एस, डी, सी, रुपए, क्रेडिट्स या स्वैग के रूप में,| साथ में एक वेरिफ़ाइड सर्टिफ़िकेट भी।",
                "cap": "Rewards मिलते हैं USDC, रुपये, credits या swag के रूप में, साथ में एक verified certificate भी!",
            }
        ],
    },
    {
        "id": "b08_render",
        "lead_in": 0.14,
        "tail_pad": 0.16,
        "segments": [
            {
                "tts": "और हाँ, क्राफ्टोरा पर तुम्हें सिर्फ नए मौके ही नहीं, बल्कि सही टूल्स भी मिलते हैं।",
                "cap": "Craftora पर तुम्हें सिर्फ़ नए मौके ही नहीं, बल्कि सही tools भी मिलते हैं।",
            },
            {
                "tts": "रेंडर के साथ बिल्डर्स को प्लैटफॉर्म क्रेडिट्स और स्पेशल ट्रैक प्राइजेस मिलते हैं,| ताकि तुम अपने प्रोजेक्ट्स को असल में डिप्लॉय कर सको।",
                "cap": "Render के साथ builders को platform credits और special track prizes मिलते हैं deploy करने के लिए।",
            },
        ],
    },
    {
        "id": "b09_elevenlabs",
        "lead_in": 0.14,
        "tail_pad": 0.18,
        "segments": [
            {
                "tts": "इलेवन लैब्स के साथ वॉइस, ए आई क्रेडिट्स और ट्रैक प्राइजेस मिलते हैं।",
                "cap": "ElevenLabs के साथ voice AI credits और track prizes मिलते हैं।",
            },
            {
                "tts": "हर पार्टनरशिप का एक ही मकसद है, तुम्हें ऐसे टूल्स देना,| जिनसे तुम असली प्रोडक्ट्स बना सको।",
                "cap": "हर partnership का मकसद: तुम्हें ऐसे tools देना जिनसे तुम असली products बना सको!",
            },
        ],
    },
    {
        "id": "b10_osen_cta",
        "lead_in": 0.14,
        "tail_pad": 0.90,
        "segments": [
            {
                "tts": "क्राफ्टोरा को, ओसेन ने बनाया है।| ओसेन अब तक बीस से ज़्यादा इवेंट्स ऑर्गनाइज कर चुका है| और पैंतीस से ज़्यादा सिटीज में दो सौ से ज़्यादा इवेंट्स को सपोर्ट कर चुका है।",
                "cap": "Craftora को OSEN ने बनाया है — 20+ events organized और 35+ cities में 200+ events supported।",
            },
            {
                "tts": "तो अपना अगला बिल्ड, ढूँढो या अपना हैकाथॉन होस्ट करो, सीधे क्राफ्टोरा डॉट टेक पर।| चलो मिलकर कुछ शानदार बनाते हैं।",
                "cap": "अपना अगला build ढूँढो या hackathon host करो सीधे craftora.tech पर। चलो, मिलकर कुछ शानदार बनाते हैं!",
            },
        ],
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
    mag = np.max(np.abs(arr), axis=-1) if arr.ndim == 2 else np.abs(arr)
    above = np.where(mag > thresh)[0]
    if len(above) == 0:
        return arr
    pad = int(0.04 * sr)
    s = max(0, int(above[0]) - pad)
    e = min(len(arr), int(above[-1]) + pad)
    return arr[s:e]


def _prepare_openverse_music_bed(duration_sec: float) -> tuple[np.ndarray, list[float], dict]:
    """Decode & master verified Openverse upbeat commercial music bed (zero vocals, no sleepy calm fallback)."""
    track_id = OPENVERSE_PRIMARY_ID
    mp3_path = OPENVERSE_DIR / f"openverse_{track_id}.mp3"
    lic_path = OPENVERSE_DIR / f"openverse_{track_id}.license.json"
    if not (mp3_path.exists() and lic_path.exists()):
        mp3_path, lic_path = OPENVERSE_MUSIC_MP3, OPENVERSE_LICENSE_JSON

    if mp3_path.exists() and lic_path.exists():
        import librosa

        lic_meta = json.loads(lic_path.read_text(encoding="utf-8"))
        raw_wav = AUDIO_DIR / "_openverse_music_48k.wav"
        fade_out_dur = 1.45
        fade_out_st = max(0.0, duration_sec - fade_out_dur)
        start_offset = 0.90  # skip quiet pre-attack lead-in so groove lands cleanly at t=0
        if (duration_sec + start_offset) <= 98.2:
            af = (
                f"aresample={SR},"
                f"aformat=sample_fmts=fltp:channel_layouts=stereo,"
                f"atrim={start_offset:.3f}:{start_offset + duration_sec:.3f},asetpts=PTS-STARTPTS,"
                f"highpass=f=38,"
                f"acompressor=threshold=-20dB:ratio=2.4:attack=12:release=200,"
                f"afade=t=in:st=0:d=0.18,"
                f"afade=t=out:st={fade_out_st:.3f}:d={fade_out_dur:.3f}"
            )
            subprocess.run(
                [_ffmpeg(), "-y", "-i", str(mp3_path), "-af", af, "-c:a", "pcm_f32le", str(raw_wav)],
                check=True,
                capture_output=True,
            )
        else:
            # Seamlessly extend upbeat primary track with an overlapping phrase tail rather than switching tracks.
            fc_ext = (
                f"[0:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo,asplit[a][b];"
                f"[a]atrim={start_offset:.3f}:94.5,asetpts=PTS-STARTPTS[p1];"
                f"[b]atrim=72.0:96.0,asetpts=PTS-STARTPTS[p2];"
                f"[p1][p2]acrossfade=d=2.0:c1=tri:c2=tri,"
                f"atrim=0:{duration_sec:.3f},asetpts=PTS-STARTPTS,"
                f"highpass=f=38,"
                f"acompressor=threshold=-20dB:ratio=2.4:attack=12:release=200,"
                f"afade=t=in:st=0:d=0.18,"
                f"afade=t=out:st={fade_out_st:.3f}:d={fade_out_dur:.3f}[out]"
            )
            subprocess.run(
                [_ffmpeg(), "-y", "-i", str(mp3_path), "-filter_complex", fc_ext, "-map", "[out]", "-c:a", "pcm_f32le", str(raw_wav)],
                check=True,
                capture_output=True,
            )
        arr, _ = sf.read(str(raw_wav), dtype="float32")
        raw_wav.unlink(missing_ok=True)
        n_target = int(round(duration_sec * SR))
        if len(arr) < n_target:
            pad = np.zeros((n_target - len(arr), 2), dtype=np.float32)
            arr = np.concatenate([arr, pad], axis=0)
        elif len(arr) > n_target:
            arr = arr[:n_target]
        rms_val = float(np.sqrt(np.mean(np.square(arr)))) or 1e-6
        arr = (arr * (0.072 / rms_val)).astype(np.float32)

        mono_22k = librosa.resample(arr.mean(axis=1), orig_sr=SR, target_sr=22050)
        tempo, beats = librosa.beat.beat_track(y=mono_22k, sr=22050)
        bpm_val = round(float(np.atleast_1d(tempo)[0]), 2)
        beat_times = [round(float(x), 3) for x in librosa.frames_to_time(beats, sr=22050) if x <= duration_sec]

        audio_license = {
            "source": f"openverse-{lic_meta.get('provider', 'freesound')}",
            "openverse_id": lic_meta.get("id"),
            "title": lic_meta.get("title", "Path To Victory (Upbeat, Energetic, Optimistic)"),
            "creator": lic_meta.get("creator", "UNIVERSFIELD"),
            "creator_url": lic_meta.get("creator_url", ""),
            "foreign_landing_url": lic_meta.get("foreign_landing_url", ""),
            "license": f"CC-{lic_meta.get('license', 'BY')} {lic_meta.get('license_version', '4.0')}".strip(),
            "license_url": lic_meta.get("license_url", "https://creativecommons.org/licenses/by/4.0/"),
            "attribution": lic_meta.get("attribution", ""),
            "commercial_ok": bool(lic_meta.get("commercial_ok", True)),
            "requires_attribution": bool(lic_meta.get("requires_attribution", True)),
            "duration_sec": duration_sec,
            "tempo_bpm": bpm_val,
            "beat_times_sec": beat_times,
        }
        return np.clip(arr, -0.9, 0.9).astype(np.float32), beat_times, audio_license

    mix1d, beat_times = _synth_music_bed(duration_sec, bpm=126.0)
    audio_license = {
        "source": "filmcraft-synthesized-cc0",
        "title": "Craftora Hinglish Tech Synth Score (126 BPM)",
        "creator": "FilmCraft Sound Designer",
        "license": "CC0-1.0",
        "commercial_ok": True,
        "duration_sec": duration_sec,
        "tempo_bpm": 126.0,
        "beat_times_sec": beat_times,
    }
    return np.stack([mix1d, mix1d], axis=-1), beat_times, audio_license


def _synth_music_bed(duration_sec: float, bpm: float = 126.0) -> tuple[np.ndarray, list[float]]:
    n = int(round(duration_sec * SR))
    t = np.arange(n, dtype=np.float64) / SR
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0

    # Modern uplifting tech progression (C#m -> A -> E -> B)
    roots = [138.59, 110.00, 82.41, 123.47]
    chord_notes = [
        [277.18, 329.63, 415.30, 554.37],
        [220.00, 277.18, 329.63, 440.00],
        [164.81, 207.65, 246.94, 329.63],
        [246.94, 311.13, 369.99, 493.88],
    ]

    bar_idx = (t // bar_sec).astype(int) % 4
    beat_pos = (t % beat_sec) / beat_sec
    eighth_pos = (t % (beat_sec / 2.0)) / (beat_sec / 2.0)

    pad = np.zeros(n, dtype=np.float64)
    arp = np.zeros(n, dtype=np.float64)
    bass = np.zeros(n, dtype=np.float64)
    step_idx = (t // (beat_sec / 2.0)).astype(int) % 8

    for b_i, notes in enumerate(chord_notes):
        m_bar = bar_idx == b_i
        if np.any(m_bar):
            pad[m_bar] = sum(0.05 * np.sin(2 * np.pi * f * t[m_bar]) for f in notes)
            sidechain = np.minimum(1.0, beat_pos[m_bar] * 3.5)
            bass[m_bar] = 0.11 * np.sin(2 * np.pi * roots[b_i] * t[m_bar]) * sidechain
        for s_i in range(8):
            m = m_bar & (step_idx == s_i)
            if np.any(m):
                freq = notes[s_i % len(notes)] * (2.0 if s_i in {3, 7} else 1.0)
                arp[m] = 0.075 * np.sin(2 * np.pi * freq * t[m]) * np.exp(-eighth_pos[m] * 7.5)

    kick = 0.16 * np.sin(2 * np.pi * (55.0 + 95.0 * np.exp(-beat_pos * 30.0)) * t) * np.exp(-beat_pos * 14.0)
    offbeat = ((t + beat_sec / 2.0) % beat_sec) / beat_sec
    rng = np.random.default_rng(77)
    hat_noise = np.diff(rng.normal(0.0, 1.0, n), prepend=0.0) * 0.5
    hat = 0.03 * hat_noise * np.exp(-offbeat * 26.0)

    fade_in = np.minimum(1.0, t / 0.35)
    tail_start = max(0.0, duration_sec - 1.4)
    fade_out = np.where(t > tail_start, np.clip((duration_sec - t) / 1.4, 0.0, 1.0) ** 1.4, 1.0)
    groove_mult = np.where(t > tail_start, 0.25, 1.0)

    mix = (pad + arp * groove_mult + (kick + bass + hat) * groove_mult) * fade_in * fade_out
    beat_times = [round(k * beat_sec, 3) for k in range(int(duration_sec / beat_sec) + 1)]
    return np.clip(mix, -0.85, 0.85).astype(np.float32), beat_times


def _add_sfx_click(buf: np.ndarray, time_sec: float, gain: float = 0.22, pitch_hz: float = 1280.0) -> None:
    i0 = int(round(time_sec * SR))
    dur_n = int(0.045 * SR)
    if i0 < 0 or i0 + dur_n >= len(buf):
        return
    t = np.arange(dur_n, dtype=np.float64) / SR
    sig = gain * (0.6 * np.sin(2 * np.pi * pitch_hz * t) + 0.4 * np.sin(2 * np.pi * pitch_hz * 1.5 * t)) * np.exp(-t * 92.0)
    buf[i0 : i0 + dur_n] += sig.astype(np.float32)


def _add_sfx_whoosh(buf: np.ndarray, time_sec: float, gain: float = 0.13) -> None:
    i0 = max(0, int(round((time_sec - 0.13) * SR)))
    dur_n = int(0.24 * SR)
    if i0 + dur_n >= len(buf):
        return
    t = np.arange(dur_n, dtype=np.float64) / SR
    raw = np.random.default_rng(i0 + 19).normal(0.0, 1.0, dur_n)
    smooth = np.convolve(raw, np.ones(18) / 18.0, mode="same")
    env = np.sin(np.pi * t / 0.24) ** 1.6
    tone = 0.22 * np.sin(2 * np.pi * (170 + 250 * (t / 0.24)) * t)
    buf[i0 : i0 + dur_n] += (gain * (smooth * 0.7 + tone) * env).astype(np.float32)


def _add_sfx_chime(buf: np.ndarray, time_sec: float, gain: float = 0.18) -> None:
    i0 = int(round(time_sec * SR))
    dur_n = int(0.45 * SR)
    if i0 < 0 or i0 + dur_n >= len(buf):
        return
    t = np.arange(dur_n, dtype=np.float64) / SR
    sig = gain * (0.5 * np.sin(2 * np.pi * 659.25 * t) + 0.35 * np.sin(2 * np.pi * 830.61 * t) + 0.3 * np.sin(2 * np.pi * 1108.73 * t)) * np.exp(-t * 7.5)
    buf[i0 : i0 + dur_n] += sig.astype(np.float32)


def _add_sfx_hook_impact(buf: np.ndarray, time_sec: float, gain: float = 0.24) -> None:
    i0 = max(0, int(round(time_sec * SR)))
    dur_n = int(0.32 * SR)
    if i0 + dur_n >= len(buf):
        return
    t = np.arange(dur_n, dtype=np.float64) / SR
    sub = np.sin(2 * np.pi * (95.0 * np.exp(-t * 14.0) + 46.0) * t) * np.exp(-t * 9.5)
    transient = np.sin(2 * np.pi * 1180.0 * t) * np.exp(-t * 45.0) * 0.25
    buf[i0 : i0 + dur_n] += (gain * (sub + transient)).astype(np.float32)


def _split_caption_chunks(cap_text: str, start_sec: float, end_sec: float, start_idx: int) -> list[dict]:
    """Split a long bilingual line into clean 1-line/2-line 9-word subtitles anchored cleanly to exact speech window."""
    words = cap_text.split()
    if len(words) <= 10:
        groups = [words]
    else:
        mid = math.ceil(len(words) / 2)
        groups = [words[:mid], words[mid:]]

    total_chars = max(1, sum(len(" ".join(g)) for g in groups))
    dur = max(0.4, end_sec - start_sec)
    cursor = start_sec
    out = []
    kw = {"craftora", "craftora.tech", "github", "buildathon", "3,500", "34", "24", "48", "transparently", "live", "sprints", "funded", "usdc,", "usdc", "verified", "render", "deploy", "elevenlabs", "voice", "ai", "osen", "20+", "35+", "200+"}
    for idx_off, g in enumerate(groups):
        txt = " ".join(g)
        g_dur = dur * (len(txt) / total_chars)
        g_end = min(end_sec, cursor + g_dur)
        w_dt = max(0.05, (g_end - cursor) / max(1, len(g)))
        word_objs = []
        for wi, tok in enumerate(g):
            word_objs.append(
                {
                    "word": tok,
                    "start_sec": round(cursor + wi * w_dt, 3),
                    "end_sec": round(cursor + (wi + 1) * w_dt, 3),
                    "highlight": tok.lower().strip(",.?!") in kw,
                }
            )
        out.append(
            {
                "index": start_idx + idx_off,
                "start_sec": round(cursor, 3),
                "end_sec": round(g_end, 3),
                "text": txt,
                "words": word_objs,
            }
        )
        cursor = g_end
    return out


def main() -> None:
    remix_only = "--remix-only" in sys.argv[1:]
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    eng = None
    if not remix_only:
        eng = VoiceEngine()
        provs = {p["id"]: p for p in eng.available_providers()}
        if not (provs.get("chatterbox") and provs["chatterbox"].get("installed")):
            raise RuntimeError(
                "Chatterbox Multilingual V3 local weights are required before rendering Craftora Hindi audio."
            )

    cur_sec = 0.0
    beats_meta = []
    audio_clips: list[tuple[float, np.ndarray]] = []
    captions = []
    cap_idx = 1

    for b in BEATS:
        b_start = round(cur_sec, 3)
        seg_t = round(b_start + b["lead_in"], 3)
        sub_segs = []

        for s_i, seg in enumerate(b["segments"]):
            wav_p = AUDIO_DIR / f"{b['id']}_{s_i + 1}.wav"
            if remix_only and wav_p.exists():
                arr48, read_sr = sf.read(str(wav_p), dtype="float32")
                if read_sr != SR:
                    arr48 = (
                        np.stack([_resample(arr48[:, 0], read_sr, SR), _resample(arr48[:, 1], read_sr, SR)], axis=-1)
                        if arr48.ndim == 2
                        else _resample(arr48, read_sr, SR)
                    )
                if arr48.ndim == 1:
                    arr48 = np.stack([arr48, arr48], axis=-1)
            else:
                if eng is None:
                    eng = VoiceEngine()
                clauses = [c.strip() for c in seg["tts"].split("|") if c.strip()]
                clause_arrays: list[np.ndarray] = []
                for c_i, clause in enumerate(clauses):
                    tmp_wav = AUDIO_DIR / f"_{b['id']}_{s_i + 1}_c{c_i + 1}.wav"
                    max_exp_dur = max(4.5, len(clause.split()) * 0.72 + 2.2)
                    c_arr = None
                    for _try in range(3):
                        meta = eng.synthesize_segment(
                            text=clause,
                            out_wav=tmp_wav,
                            preset="hinglish-narrator",
                            provider="chatterbox",
                            language="hinglish",
                            speed=1.12,
                        )
                        if meta.get("provider_used") != "chatterbox":
                            raise RuntimeError(
                                f"Expected Chatterbox provider for {b['id']}_{s_i + 1}, got {meta.get('provider_used')}"
                            )
                        cand_arr, cand_sr = sf.read(str(tmp_wav), dtype="float32")
                        tmp_wav.unlink(missing_ok=True)
                        if cand_sr != SR:
                            if cand_arr.ndim == 2:
                                cand_arr = np.stack([_resample(cand_arr[:, 0], cand_sr, SR), _resample(cand_arr[:, 1], cand_sr, SR)], axis=-1)
                            else:
                                cand_arr = _resample(cand_arr, cand_sr, SR)
                        if cand_arr.ndim == 1:
                            cand_arr = np.stack([cand_arr, cand_arr], axis=-1)
                        cand_arr = _trim_silence(cand_arr, SR)
                        c_arr = cand_arr
                        if (len(cand_arr) / SR) <= max_exp_dur:
                            break
                        print(
                            f"Retrying clause {b['id']}_{s_i + 1}_c{c_i + 1} due to excessive dur {(len(cand_arr)/SR):.2f}s > {max_exp_dur:.2f}s",
                            flush=True,
                        )
                    assert c_arr is not None
                    print(f"[{b['id']}_{s_i + 1}_c{c_i + 1}] dur={len(c_arr)/SR:.2f}s :: {clause}", flush=True)
                    if clause_arrays:
                        clause_arrays.append(np.zeros((int(0.06 * SR), 2), dtype=np.float32))
                    clause_arrays.append(c_arr)

                arr48 = np.concatenate(clause_arrays, axis=0) if clause_arrays else np.zeros((SR, 2), dtype=np.float32)
                seg_rms = float(np.sqrt(np.mean(np.square(arr48))))
                if len(arr48) < int(0.45 * SR) or seg_rms < 0.008:
                    raise RuntimeError(
                        f"Segment {b['id']}_{s_i + 1} failed audio sanity check (len={len(arr48)}, rms={seg_rms:.5f})"
                    )

                sf.write(str(wav_p), arr48, SR)

            s_dur = len(arr48) / SR
            s_end = round(seg_t + s_dur, 3)
            audio_clips.append((seg_t, arr48))

            sub_segs.append({"start_sec": seg_t, "end_sec": s_end, "text": seg["cap"]})
            new_caps = _split_caption_chunks(seg["cap"], seg_t, s_end, cap_idx)
            captions.extend(new_caps)
            cap_idx += len(new_caps)

            seg_t = round(s_end + 0.11, 3)

        raw_end = (sub_segs[-1]["end_sec"] if sub_segs else b_start + 1.0) + b["tail_pad"]
        frames = max(60, int(round((raw_end - b_start) * 30.0)))
        b_dur = round(frames / 30.0, 3)

        beats_meta.append(
            {
                "id": b["id"],
                "start_sec": b_start,
                "duration_sec": b_dur,
                "start_frame": int(round(b_start * 30)),
                "duration_frames": frames,
                "sub_segments": sub_segs,
            }
        )
        cur_sec = round(b_start + b_dur, 3)

    total_duration = round(cur_sec, 3)
    total_frames = int(round(total_duration * 30))
    n_total = int(math.ceil(total_duration * SR))

    vo_buf = np.zeros((n_total, 2), dtype=np.float32)
    for st, arr in audio_clips:
        i0 = int(round(st * SR))
        i1 = min(n_total, i0 + len(arr))
        vo_buf[i0:i1] += arr[: i1 - i0]

    peak = float(np.max(np.abs(vo_buf)) or 1.0)
    if peak > 0.85:
        vo_buf = (vo_buf / peak) * 0.85
    vo_wav = AUDIO_DIR / "hindi_vo_master.wav"
    sf.write(str(vo_wav), vo_buf, SR)

    music_arr, beat_times, audio_license = _prepare_openverse_music_bed(total_duration)
    if len(music_arr) < n_total:
        music_arr = np.concatenate([music_arr, np.zeros((n_total - len(music_arr), 2), dtype=np.float32)], axis=0)
    elif len(music_arr) > n_total:
        music_arr = music_arr[:n_total]
    music_wav = AUDIO_DIR / "hindi_music_bed.wav"
    sf.write(str(music_wav), music_arr, SR)

    sfx_buf = np.zeros(n_total, dtype=np.float32)
    _add_sfx_hook_impact(sfx_buf, 0.04, gain=0.22)
    for idx, bm in enumerate(beats_meta):
        if idx > 0:
            _add_sfx_whoosh(sfx_buf, bm["start_sec"], gain=0.14)
        if bm["id"] in {"b03_scale", "b06_sprints", "b10_osen_cta"}:
            _add_sfx_hook_impact(sfx_buf, bm["start_sec"] + 0.02, gain=0.16)
        if bm["id"] == "b04_hackathons":
            _add_sfx_click(sfx_buf, bm["start_sec"] + 1.4, gain=0.20, pitch_hz=1180)
            _add_sfx_click(sfx_buf, bm["start_sec"] + 4.0, gain=0.18, pitch_hz=1440)
        elif bm["id"] == "b06_sprints":
            for k in range(5):
                _add_sfx_click(sfx_buf, bm["start_sec"] + 1.2 + k * 1.05, gain=0.15, pitch_hz=880 + k * 130)
            _add_sfx_chime(sfx_buf, bm["start_sec"] + 5.8, gain=0.18)
        elif bm["id"] in {"b07_rewards", "b08_render", "b09_elevenlabs"}:
            _add_sfx_chime(sfx_buf, bm["start_sec"] + 1.5, gain=0.16)
        elif bm["id"] == "b10_osen_cta":
            _add_sfx_chime(sfx_buf, bm["start_sec"] + bm["duration_sec"] - 2.3, gain=0.20)

    sfx_wav = AUDIO_DIR / "hindi_sfx.wav"
    sf.write(str(sfx_wav), np.stack([sfx_buf, sfx_buf], axis=-1), SR)

    master_wav = AUDIO_DIR / "craftora_hindi_master_audio.wav"
    fc = (
        "[0:a]aresample=48000,highpass=f=85,lowpass=f=11200,"
        "equalizer=f=135:t=q:w=1.1:g=1.8,equalizer=f=430:t=q:w=1.4:g=-1.8,"
        "equalizer=f=2400:t=q:w=1.2:g=1.6,"
        "acompressor=threshold=-19dB:ratio=2.5:attack=5:release=80,asplit[vo_m][vo_sc];"
        "[1:a]aresample=48000,volume=0.72[mus];"
        "[mus][vo_sc]sidechaincompress=threshold=0.025:ratio=2.2:attack=15:release=210[mus_d];"
        "[2:a]aresample=48000[sfx];"
        "[vo_m][mus_d][sfx]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=8[out]"
    )
    subprocess.run(
        [
            _ffmpeg(),
            "-y",
            "-i",
            str(vo_wav),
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

    def _ts(sec: float, comma: bool) -> str:
        ms = int(round(max(0.0, sec) * 1000))
        h, r = divmod(ms, 3600000)
        m, r = divmod(r, 60000)
        s, msp = divmod(r, 1000)
        return f"{h:02d}:{m:02d}:{s:02d}{',' if comma else '.'}{msp:03d}"

    srt, vtt = [], ["WEBVTT", ""]
    for c in captions:
        srt.extend([str(c["index"]), f"{_ts(c['start_sec'], True)} --> {_ts(c['end_sec'], True)}", c["text"], ""])
        vtt.extend([f"{_ts(c['start_sec'], False)} --> {_ts(c['end_sec'], False)}", c["text"], ""])

    (PROJ_DIR / "captions.srt").write_text("\n".join(srt), encoding="utf-8")
    (PROJ_DIR / "captions.vtt").write_text("\n".join(vtt), encoding="utf-8")
    (PROJ_DIR / "captions.json").write_text(json.dumps(captions, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROJ_DIR / "audio_license.json").write_text(json.dumps(audio_license, indent=2, ensure_ascii=False), encoding="utf-8")

    timing = {
        "project_id": "craftora_hindi_marketing",
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "duration_sec": total_duration,
        "total_frames": total_frames,
        "voice_engine": "chatterbox",
        "voice_preset": "hinglish-narrator",
        "masterAudioPath": str(master_wav.resolve()),
        "beats": beats_meta,
        "captions": captions,
        "assets": {
            "event_workshop": str((ASSETS_DIR / "event_photo_2.png").resolve()),
            "event_hackathon": str((ASSETS_DIR / "event_photo_3.png").resolve()),
            "event_demoday": str((ASSETS_DIR / "event_photo_4.png").resolve()),
            "event_meetup": str((ASSETS_DIR / "event_photo_5.png").resolve()),
            "event_awards": str((ASSETS_DIR / "event_photo_6.png").resolve()),
        },
        "audio_license": audio_license,
    }
    (PROJ_DIR / "craftora_hindi_timing.json").write_text(json.dumps(timing, indent=2, ensure_ascii=False), encoding="utf-8")

    proj_json_path = PROJ_DIR / "project.json"
    if proj_json_path.exists():
        proj_meta = json.loads(proj_json_path.read_text(encoding="utf-8"))
        proj_meta["duration_sec"] = total_duration
        proj_meta["voice_engine"] = "chatterbox"
        proj_meta["voice_preset"] = "hinglish-narrator"
        proj_meta["audio_license"] = audio_license
        proj_json_path.write_text(json.dumps(proj_meta, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"Synthesized Chatterbox V3 Hinglish Craftora audio ({audio_license.get('source')}): "
        f"{total_duration:.2f}s ({total_frames} frames), {len(captions)} captions"
    )


if __name__ == "__main__":
    main()
