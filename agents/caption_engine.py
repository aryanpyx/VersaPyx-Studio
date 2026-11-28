"""Agent 08: Caption Intelligence Agent.

Generates word-level transcripts using WhisperX (English, Hindi, Hinglish),
supports optional speaker segmentation, avoids visual overlap, and exports SRT, VTT, and JSON.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from engine.hardware import HardwareProfile
from engine.models import CaptionSegment, CaptionWord


def _format_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3_600_000
    m = (ms % 3_600_000) // 60_000
    s = (ms % 60_000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def _format_vtt_time(sec: float) -> str:
    return _format_srt_time(sec).replace(",", ".")


def export_subtitles(segments: list[CaptionSegment], out_dir: Path, stem: str = "captions") -> dict[str, str]:
    """Write SRT, VTT, and word-timed JSON subtitle files."""
    out_dir.mkdir(parents=True, exist_ok=True)
    srt_path = out_dir / f"{stem}.srt"
    vtt_path = out_dir / f"{stem}.vtt"
    json_path = out_dir / f"{stem}.json"

    srt_lines: list[str] = []
    vtt_lines: list[str] = ["WEBVTT", ""]
    for idx, seg in enumerate(segments, start=1):
        prefix = f"[{seg.speaker}] " if seg.speaker else ""
        srt_lines.extend([str(idx), f"{_format_srt_time(seg.start_sec)} --> {_format_srt_time(seg.end_sec)}", f"{prefix}{seg.text}", ""])
        vtt_lines.extend([f"{_format_vtt_time(seg.start_sec)} --> {_format_vtt_time(seg.end_sec)}", f"{prefix}{seg.text}", ""])

    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")
    json_path.write_text(json.dumps([s.model_dump() for s in segments], indent=2, ensure_ascii=False), encoding="utf-8")
    return {"srt": str(srt_path), "vtt": str(vtt_path), "json": str(json_path)}


def generate_captions(
    audio_or_video_path: str | Path | None,
    hw: HardwareProfile,
    language: str = "en",
    script_text: str | None = None,
    target_duration_sec: float = 15.0,
) -> list[CaptionSegment]:
    """Generate word-level synchronized captions via WhisperX or deterministic script timing."""
    # If explicit script_text is given without a spoken track, align cleanly across timeline
    if script_text and (not audio_or_video_path or not Path(audio_or_video_path).exists()):
        return align_script_to_captions(script_text, target_duration_sec)

    if not audio_or_video_path or not Path(audio_or_video_path).exists():
        return []

    lang_code = "hi" if language == "hi" else ("en" if language in {"en", "hinglish"} else language)
    model_name = os.environ.get("FILMCRAFT_WHISPER_MODEL", "small")

    try:
        import whisperx  # type: ignore

        device = hw.whisper_device
        compute = hw.whisper_compute_type
        model = whisperx.load_model(model_name, device, compute_type=compute, language=lang_code)
        audio = whisperx.load_audio(str(audio_or_video_path))
        result = model.transcribe(audio, batch_size=4 if hw.low_memory_mode else 8, language=lang_code)

        # Forced word-level alignment
        try:
            align_model, metadata = whisperx.load_align_model(language_code=result.get("language", lang_code), device=device)
            result = whisperx.align(result["segments"], align_model, metadata, audio, device, return_char_alignments=False)
        except Exception:
            pass

        hf_token = os.environ.get("HF_TOKEN")
        if hf_token:
            try:
                diarize_model = whisperx.diarize.DiarizationPipeline(use_auth_token=hf_token, device=device)
                diarize_segments = diarize_model(audio)
                result = whisperx.assign_word_speakers(diarize_segments, result)
            except Exception:
                pass

        segments: list[CaptionSegment] = []
        for idx, seg in enumerate(result.get("segments", []), start=1):
            words = [
                CaptionWord(
                    word=str(w.get("word", "")).strip(),
                    start_sec=round(float(w.get("start", seg.get("start", 0.0))), 3),
                    end_sec=round(float(w.get("end", seg.get("end", 0.0))), 3),
                    speaker=w.get("speaker"),
                    highlight=len(str(w.get("word", "")).strip()) >= 6,
                )
                for w in seg.get("words", [])
                if str(w.get("word", "")).strip()
            ]
            txt = str(seg.get("text", "")).strip()
            if txt:
                segments.append(
                    CaptionSegment(
                        index=idx,
                        start_sec=round(float(seg.get("start", 0.0)), 3),
                        end_sec=round(float(seg.get("end", 0.0)), 3),
                        text=txt,
                        speaker=seg.get("speaker"),
                        words=words,
                    )
                )
        if segments:
            return segments
    except Exception:
        pass

    if script_text:
        return align_script_to_captions(script_text, target_duration_sec)
    return []


def align_script_to_captions(script_text: str, duration_sec: float) -> list[CaptionSegment]:
    """Convert text script lines into evenly paced word-timed CaptionSegments."""
    words = [w.strip() for w in script_text.replace("\n", " ").split() if w.strip()]
    if not words:
        return []
    usable_start = 0.6
    usable_end = max(usable_start + 1.0, duration_sec - 1.8)
    step = (usable_end - usable_start) / len(words)

    segments: list[CaptionSegment] = []
    chunk_size = 5
    for s_idx, i in enumerate(range(0, len(words), chunk_size), start=1):
        chunk = words[i : i + chunk_size]
        seg_start = usable_start + i * step
        seg_end = usable_start + (i + len(chunk)) * step
        cap_words = []
        for j, w in enumerate(chunk):
            ws = seg_start + j * step
            we = ws + step * 0.94
            cap_words.append(
                CaptionWord(
                    word=w,
                    start_sec=round(ws, 3),
                    end_sec=round(we, 3),
                    highlight=len(w.strip(",.!?")) >= 6 or j == 0,
                )
            )
        segments.append(
            CaptionSegment(
                index=s_idx,
                start_sec=round(seg_start, 3),
                end_sec=round(seg_end, 3),
                text=" ".join(chunk),
                words=cap_words,
            )
        )
    return segments
