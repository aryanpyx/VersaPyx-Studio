"""Official Openverse REST API v1 client with strict license and attribution verification."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

OPENVERSE_BASE = "https://api.openverse.org/v1"
COMMERCIAL_LICENSES = {"cc0", "pdm", "by", "by-sa"}


class OpenverseClient:
    """Queries Openverse audio and image catalogs and verifies commercial-use licenses."""

    def __init__(self, cache_dir: Path | None = None) -> None:
        self.user_agent = os.environ.get("OPENVERSE_USER_AGENT", "FilmCraftStudio/1.0")
        self.cache_dir = cache_dir or (Path(__file__).resolve().parent.parent.parent / "assets" / "openverse_cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._token: str | None = None

    def _headers(self) -> dict[str, str]:
        headers = {"User-Agent": self.user_agent, "Accept": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def search_audio(
        self,
        query: str,
        min_duration_sec: float = 12.0,
        max_duration_sec: float = 240.0,
        page_size: int = 10,
        commercial_only: bool = True,
    ) -> list[dict[str, Any]]:
        """Search Openverse audio tracks and filter by verified open licenses."""
        params: dict[str, str] = {
            "q": query,
            "page_size": str(page_size),
        }
        if commercial_only:
            params["license_type"] = "commercial"
        url = f"{OPENVERSE_BASE}/audio/?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers=self._headers())
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            return [{"error": str(exc), "source": "openverse", "query": query}]

        verified: list[dict[str, Any]] = []
        for item in data.get("results", []):
            lic = (item.get("license") or "").lower()
            if commercial_only and lic not in COMMERCIAL_LICENSES:
                continue
            dur_ms = item.get("duration") or 0
            dur_sec = dur_ms / 1000.0 if dur_ms > 1000 else float(dur_ms)
            if dur_sec and (dur_sec < min_duration_sec or dur_sec > max_duration_sec):
                continue
            audio_url = item.get("url") or ""
            if not audio_url:
                continue
            verified.append(
                {
                    "id": item.get("id"),
                    "title": item.get("title") or "Untitled Track",
                    "creator": item.get("creator") or "Unknown Creator",
                    "creator_url": item.get("creator_url") or "",
                    "url": audio_url,
                    "foreign_landing_url": item.get("foreign_landing_url") or "",
                    "license": lic.upper(),
                    "license_version": item.get("license_version") or "",
                    "license_url": item.get("license_url") or "",
                    "attribution": item.get("attribution")
                    or f"{item.get('title', 'Track')} by {item.get('creator', 'Unknown')} ({lic.upper()})",
                    "commercial_ok": lic in COMMERCIAL_LICENSES,
                    "requires_attribution": lic not in {"cc0", "pdm"},
                    "duration_sec": round(dur_sec, 2),
                    "provider": item.get("provider") or "openverse",
                    "filetype": item.get("filetype") or "mp3",
                }
            )
        return verified

    def download_verified_audio(self, track: dict[str, Any], dest_dir: Path | None = None) -> Path | None:
        """Download a verified Openverse audio file and write an attribution sidecar JSON."""
        if not track.get("url") or not track.get("commercial_ok"):
            return None
        target_dir = dest_dir or self.cache_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        ext = (track.get("filetype") or "mp3").lstrip(".").lower()
        if ext not in {"mp3", "wav", "ogg", "flac", "aac", "m4a"}:
            ext = "mp3"
        safe_id = "".join(ch for ch in str(track.get("id", "track")) if ch.isalnum() or ch in "-_")
        out_path = target_dir / f"openverse_{safe_id}.{ext}"
        meta_path = target_dir / f"openverse_{safe_id}.license.json"

        if not out_path.exists() or out_path.stat().st_size < 1024:
            from engine.security import validate_http_url
            safe_url = validate_http_url(str(track["url"]), allow_localhost=True)
            req = urllib.request.Request(safe_url, headers={"User-Agent": self.user_agent})
            with urllib.request.urlopen(req, timeout=30) as resp, out_path.open("wb") as fh:
                fh.write(resp.read())

        with meta_path.open("w", encoding="utf-8") as fh:
            json.dump(track, fh, indent=2)
        return out_path
