"""Framecap Caption Studio bridge, standalone HTML server probe, and bidirectional SRT sync."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR

FRAMECAP_REPO = ROOT_DIR / "integrations" / "repos" / "Framecap"
FRAMECAP_HTML = FRAMECAP_REPO / "Framecap_Caption_Studio.html"
FRAMECAP_SKILL_DIR = ROOT_DIR / ".agents" / "skills" / "framecap"

_SRT_TIME_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})"
)
_SPEAKER_PREFIX_RE = re.compile(r"^\[([^\]]+)\]\s*(.+)$", re.DOTALL)


def probe_framecap() -> dict[str, Any]:
    """Return live availability telemetry for integrated Dare-Devil02/Framecap."""
    exists = FRAMECAP_HTML.exists()
    return {
        "repo_cloned": (FRAMECAP_REPO / "LICENSE").exists() and exists,
        "repo_path": str(FRAMECAP_REPO),
        "html_exists": exists,
        "skill_installed": (FRAMECAP_SKILL_DIR / "SKILL.md").exists(),
        "html_path": str(FRAMECAP_HTML) if exists else None,
        "html_size_bytes": FRAMECAP_HTML.stat().st_size if exists else 0,
        "standalone_uri": FRAMECAP_HTML.resolve().as_uri() if exists else None,
        "studio_route": "/framecap",
        "license": "MIT",
        "copyright": "2026 Abhay Pratap Singh",
    }


def _hms_to_sec(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600.0 + int(m) * 60.0 + int(s) + int(ms) / 1000.0


def _sec_to_srt(sec: float) -> str:
    ms_total = int(round(max(0.0, sec) * 1000))
    h = ms_total // 3_600_000
    m = (ms_total % 3_600_000) // 60_000
    s = (ms_total % 60_000) // 1000
    rem = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def parse_srt(srt_text: str) -> list[dict[str, Any]]:
    """Parse standard UTF-8 `.srt` subtitle text into VersaPyx `CaptionSegment` dictionaries."""
    clean = srt_text.lstrip("\ufeff").replace("\r\n", "\n").strip()
    if not clean:
        return []
    blocks = re.split(r"\n\s*\n", clean)
    segments: list[dict[str, Any]] = []
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        time_idx = 0
        if not _SRT_TIME_RE.search(lines[0]) and len(lines) > 1 and _SRT_TIME_RE.search(lines[1]):
            time_idx = 1
        m = _SRT_TIME_RE.search(lines[time_idx])
        if not m or time_idx + 1 >= len(lines):
            continue
        start_sec = round(_hms_to_sec(m.group(1), m.group(2), m.group(3), m.group(4)), 3)
        end_sec = round(max(start_sec + 0.05, _hms_to_sec(m.group(5), m.group(6), m.group(7), m.group(8))), 3)
        raw_text = " ".join(lines[time_idx + 1 :]).strip()
        speaker: str | None = None
        sm = _SPEAKER_PREFIX_RE.match(raw_text)
        if sm:
            speaker = sm.group(1).strip()
            raw_text = sm.group(2).strip()

        raw_words = [w for w in raw_text.split() if w]
        words: list[dict[str, Any]] = []
        if raw_words:
            step = (end_sec - start_sec) / len(raw_words)
            for wi, word in enumerate(raw_words):
                ws = round(start_sec + wi * step, 3)
                we = round(start_sec + (wi + 1) * step, 3)
                words.append(
                    {
                        "word": word,
                        "start_sec": ws,
                        "end_sec": we,
                        "speaker": speaker,
                        "highlight": len(word.strip(".,!?;:")) >= 6,
                    }
                )
        segments.append(
            {
                "index": len(segments) + 1,
                "start_sec": start_sec,
                "end_sec": end_sec,
                "text": raw_text,
                "speaker": speaker,
                "words": words,
            }
        )
    return segments


def captions_to_srt(captions: list[dict[str, Any]]) -> str:
    """Serialize VersaPyx caption segments into a standard UTF-8 `.srt` string for Framecap."""
    out: list[str] = []
    for idx, cap in enumerate(captions, start=1):
        start_s = float(cap.get("start_sec", 0.0))
        end_s = max(start_s + 0.05, float(cap.get("end_sec", start_s + 1.0)))
        speaker = str(cap.get("speaker") or "").strip()
        text = str(cap.get("text") or "").strip()
        if not text:
            continue
        body = f"[{speaker}] {text}" if speaker else text
        out.extend([str(idx), f"{_sec_to_srt(start_s)} --> {_sec_to_srt(end_s)}", body, ""])
    return "\n".join(out)


def export_project_srt_for_framecap(project_id: str, out_srt: str | Path | None = None) -> dict[str, Any]:
    """Export captions from `projects/<project_id>/timeline.json` to `.srt` for editing in Framecap."""
    from engine.security import sanitize_project_id
    from engine.timeline.editor import load_timeline_raw

    pid = sanitize_project_id(project_id)
    tl = load_timeline_raw(pid)
    caps = tl.get("captions") or []
    srt_text = captions_to_srt(caps)
    target = Path(out_srt).resolve() if out_srt else (ROOT_DIR / "projects" / project_id / "captions_framecap.srt")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(srt_text, encoding="utf-8")
    return {
        "project_id": project_id,
        "caption_count": len(caps),
        "srt_path": str(target),
        "srt_text": srt_text,
    }


def import_framecap_srt_to_project(project_id: str, srt_text_or_path: str | Path) -> dict[str, Any]:
    """Import an `.srt` file or raw SRT content edited in Framecap back into `timeline.json`."""
    from engine.security import resolve_safe_workspace_path, sanitize_project_id
    from engine.timeline.editor import update_timeline_global

    project_id = sanitize_project_id(project_id)
    if isinstance(srt_text_or_path, Path) or (
        isinstance(srt_text_or_path, str)
        and len(srt_text_or_path) < 300
        and "\n" not in srt_text_or_path
        and Path(srt_text_or_path).exists()
    ):
        import tempfile
        safe_p = resolve_safe_workspace_path(str(srt_text_or_path), allow_dirs=(ROOT_DIR, Path(tempfile.gettempdir())), block_sensitive=True)
        srt_text = safe_p.read_text(encoding="utf-8", errors="ignore")
    else:
        srt_text = str(srt_text_or_path)

    parsed = parse_srt(srt_text)
    if not parsed:
        raise ValueError("No valid SRT subtitle cues found in Framecap input")

    proj_dir = ROOT_DIR / "projects" / project_id
    proj_dir.mkdir(parents=True, exist_ok=True)
    saved_srt = proj_dir / "captions_framecap_imported.srt"
    saved_srt.write_text(srt_text, encoding="utf-8")
    update_timeline_global(project_id, {"captions": parsed})
    return {
        "project_id": project_id,
        "caption_count": len(parsed),
        "srt_path": str(saved_srt),
        "captions": parsed,
    }
