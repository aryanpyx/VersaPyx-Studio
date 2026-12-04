"""yt-dlp bridge for multi-platform video/audio inspection, subtitle fetch, and NLE-ready download."""
from __future__ import annotations

import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR

YTDLP_REPO = ROOT_DIR / "integrations" / "repos" / "yt-dlp"
YTDLP_SKILL_DIR = ROOT_DIR / ".agents" / "skills" / "yt-dlp"
DEFAULT_DOWNLOAD_DIR = ROOT_DIR / "Raw Clips" / "downloads"


def _find_ytdlp_exe() -> str | None:
    venv_exe = Path(sys.executable).resolve().parent / ("yt-dlp.exe" if os.name == "nt" else "yt-dlp")
    if venv_exe.is_file():
        return str(venv_exe)
    return shutil.which("yt-dlp")


def _find_ffmpeg_dir() -> str | None:
    ff = shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or shutil.which("ffmpeg")
    return str(Path(ff).resolve().parent) if ff else None


def probe_ytdlp() -> dict[str, Any]:
    """Return live availability telemetry for yt-dlp Python library, CLI binary, and cloned repo."""
    pkg_version: str | None = None
    try:
        import yt_dlp.version

        pkg_version = str(getattr(yt_dlp.version, "__version__", ""))
    except Exception:
        pkg_version = None

    ejs_installed = False
    try:
        import importlib.util

        ejs_installed = importlib.util.find_spec("yt_dlp_ejs") is not None
    except Exception:
        ejs_installed = False

    cli_path = _find_ytdlp_exe()
    node_path = shutil.which("node")
    return {
        "repo_cloned": (YTDLP_REPO / "LICENSE").exists() and (YTDLP_REPO / "yt_dlp").is_dir(),
        "repo_path": str(YTDLP_REPO),
        "skill_installed": (YTDLP_SKILL_DIR / "SKILL.md").exists(),
        "python_package_version": pkg_version,
        "binary_path": cli_path,
        "ejs_installed": ejs_installed,
        "js_runtime_node": node_path,
        "ffmpeg_available": _find_ffmpeg_dir() is not None,
        "license": "Unlicense",
    }


def _base_ydl_opts(cookies_from_browser: str | None = None) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "nocheckcertificate": False,
        "js_runtimes": {"node": {}},
    }
    ff_dir = _find_ffmpeg_dir()
    if ff_dir:
        opts["ffmpeg_location"] = ff_dir
    if cookies_from_browser:
        opts["cookiesfrombrowser"] = (cookies_from_browser.strip(),)
    return opts


def _validate_url(url: str) -> str:
    cleaned = (url or "").strip()
    if not cleaned:
        raise ValueError("URL must not be empty")
    if not re.match(r"^(https?|file)://", cleaned, re.IGNORECASE):
        raise ValueError(f"Unsupported URL scheme: {cleaned}")
    return cleaned


def extract_media_info(
    url: str,
    *,
    include_formats: bool = True,
    cookies_from_browser: str | None = None,
) -> dict[str, Any]:
    """Inspect remote media metadata, chapters, heatmap, subtitles, and formats without downloading."""
    import yt_dlp

    target = _validate_url(url)
    opts = _base_ydl_opts(cookies_from_browser)
    opts["skip_download"] = True

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(target, download=False) or {}

    raw_formats = info.get("formats") or []
    compact_formats: list[dict[str, Any]] = []
    if include_formats:
        for f in raw_formats:
            compact_formats.append(
                {
                    "format_id": f.get("format_id"),
                    "ext": f.get("ext"),
                    "resolution": f.get("resolution") or (f"{f.get('width')}x{f.get('height')}" if f.get("width") and f.get("height") else None),
                    "fps": f.get("fps"),
                    "vcodec": f.get("vcodec"),
                    "acodec": f.get("acodec"),
                    "filesize": f.get("filesize") or f.get("filesize_approx"),
                    "format_note": f.get("format_note"),
                }
            )

    subs = sorted((info.get("subtitles") or {}).keys())
    auto_subs = sorted((info.get("automatic_captions") or {}).keys())
    chapters = [
        {
            "title": c.get("title"),
            "start_time": float(c.get("start_time") or 0.0),
            "end_time": float(c.get("end_time") or 0.0),
        }
        for c in (info.get("chapters") or [])
    ]
    return {
        "id": info.get("id"),
        "title": info.get("title"),
        "uploader": info.get("uploader") or info.get("channel"),
        "duration": float(info.get("duration") or 0.0),
        "extractor": info.get("extractor_key") or info.get("extractor"),
        "webpage_url": info.get("webpage_url") or target,
        "thumbnail": info.get("thumbnail"),
        "description": str(info.get("description") or "")[:600],
        "chapters": chapters,
        "has_heatmap": bool(info.get("heatmap")),
        "subtitle_languages": subs[:20],
        "auto_caption_languages": auto_subs[:20],
        "format_count": len(raw_formats),
        "formats": compact_formats[-24:],
    }


def download_media(
    url: str,
    *,
    output_dir: str | Path | None = None,
    format_spec: str | None = None,
    audio_only: bool = False,
    write_subtitles: bool = True,
    subtitle_langs: list[str] | None = None,
    cookies_from_browser: str | None = None,
    max_height: int = 1080,
) -> dict[str, Any]:
    """Download video or audio + optional subtitles to Raw Clips/downloads for NLE or AutoClip ingest."""
    import yt_dlp

    target = _validate_url(url)
    dest_dir = Path(output_dir).resolve() if output_dir else DEFAULT_DOWNLOAD_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)

    opts = _base_ydl_opts(cookies_from_browser)
    opts.update(
        {
            "outtmpl": str(dest_dir / "%(title).90B [%(id)s].%(ext)s"),
            "restrictfilenames": True,
            "writeinfojson": True,
            "noplaylist": True,
        }
    )
    if audio_only:
        opts["format"] = format_spec or "bestaudio/best"
        opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    else:
        opts["format"] = format_spec or f"bestvideo[height<={int(max_height)}][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<={int(max_height)}]+bestaudio/best[ext=mp4]/best"
        opts["merge_output_format"] = "mp4"

    if write_subtitles:
        opts["writesubtitles"] = True
        opts["writeautomaticsub"] = True
        opts["subtitleslangs"] = subtitle_langs or ["en", "hi"]
        opts["subtitlesformat"] = "srt/vtt/best"

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(target, download=True) or {}
        prepared = Path(ydl.prepare_filename(info))

    resolved_output = prepared
    if audio_only:
        mp3 = prepared.with_suffix(".mp3")
        if mp3.is_file():
            resolved_output = mp3
    elif not resolved_output.is_file():
        mp4 = prepared.with_suffix(".mp4")
        if mp4.is_file():
            resolved_output = mp4

    vid_id = str(info.get("id") or "")
    sub_files = sorted(
        str(p.resolve())
        for ext in ("*.srt", "*.vtt")
        for p in dest_dir.glob(f"*{vid_id}*{ext[1:]}" if vid_id else ext)
    )
    return {
        "ok": resolved_output.is_file(),
        "id": vid_id,
        "title": info.get("title"),
        "duration": float(info.get("duration") or 0.0),
        "extractor": info.get("extractor_key") or info.get("extractor"),
        "audio_only": audio_only,
        "output_path": str(resolved_output.resolve()),
        "output_dir": str(dest_dir),
        "subtitles": sub_files,
    }
