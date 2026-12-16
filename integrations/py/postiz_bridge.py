"""Postiz social scheduling & publishing bridge (gitroomhq/postiz-app, AGPL-3.0).

Interacts strictly over Postiz's Public REST API v1 (/public/v1/*) or exports
valid CreatePostDto bundles locally when offline, preserving clean AGPL-3.0 boundaries.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from engine.hardware import ROOT_DIR

POSTIZ_REPO = ROOT_DIR / "integrations" / "repos" / "postiz-app"
POSTIZ_SKILL_DIR = ROOT_DIR / ".agents" / "skills" / "postiz"
POSTIZ_CONFIG_PATH = ROOT_DIR / "cache" / "postiz_config.json"
POSTIZ_DRAFTS_DIR = ROOT_DIR / "outputs" / "postiz_drafts"

DEFAULT_POSTIZ_URL = "https://api.postiz.com"

SUPPORTED_PROVIDERS: tuple[str, ...] = (
    "youtube",
    "instagram",
    "instagram-standalone",
    "tiktok",
    "tiktok-business",
    "x",
    "linkedin",
    "linkedin-page",
    "threads",
    "bluesky",
    "facebook",
    "pinterest",
    "reddit",
    "discord",
    "slack",
    "mastodon",
    "dribbble",
    "kick",
    "twitch",
    "tumblr",
)


def _normalize_base_url(url: str | None) -> str:
    cleaned = (url or DEFAULT_POSTIZ_URL).strip().rstrip("/")
    cleaned = re.sub(r"/public/v1$", "", cleaned, flags=re.IGNORECASE)
    return cleaned or DEFAULT_POSTIZ_URL


def _load_saved_config() -> dict[str, str]:
    base_url = DEFAULT_POSTIZ_URL
    api_key = ""
    try:
        from engine.db import get_preference
        db_url = get_preference("postiz.base_url")
        if db_url:
            base_url = _normalize_base_url(str(db_url))
        db_key = get_preference("postiz.api_key")
        if db_key:
            api_key = str(db_key).strip()
    except Exception:
        pass
    if POSTIZ_CONFIG_PATH.is_file():
        try:
            data = json.loads(POSTIZ_CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                if data.get("base_url"):
                    base_url = _normalize_base_url(data.get("base_url"))
                legacy_key = str(data.get("api_key") or "").strip()
                if not api_key and legacy_key:
                    from engine.security import unprotect_secret
                    api_key = unprotect_secret(legacy_key).strip()
        except Exception:
            pass
    return {"base_url": base_url, "api_key": api_key}


def get_postiz_credentials() -> tuple[str, str]:
    saved = _load_saved_config()
    base_url = _normalize_base_url(os.environ.get("POSTIZ_URL") or saved["base_url"])
    api_key = (os.environ.get("POSTIZ_API_KEY") or saved["api_key"]).strip()
    return base_url, api_key


def save_postiz_config(base_url: str | None = None, api_key: str | None = None) -> dict[str, Any]:
    """Persist Postiz Public API base URL and encrypted API key via DPAPI/SQLite."""
    from engine.db import set_preference
    from engine.security import validate_http_url

    current = _load_saved_config()
    next_url = _normalize_base_url(base_url if base_url is not None else current["base_url"])
    validate_http_url(next_url, allow_localhost=True)
    next_key = api_key.strip() if api_key is not None else current["api_key"]
    set_preference("postiz.base_url", next_url, is_secret=False)
    set_preference("postiz.api_key", next_key, is_secret=True)
    POSTIZ_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    POSTIZ_CONFIG_PATH.write_text(
        json.dumps(
            {
                "base_url": next_url,
                "api_key": "",
                "api_key_stored_securely": bool(next_key),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return probe_postiz(check_live=False)


def _mask_secret(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:4]}...{secret[-4:]}"


def probe_postiz(check_live: bool = False) -> dict[str, Any]:
    """Return Postiz repo installation status, self-host pointers, and optional live connectivity check."""
    repo_cloned = (POSTIZ_REPO / "LICENSE").exists() and (POSTIZ_REPO / "package.json").is_file()
    base_url, api_key = get_postiz_credentials()
    compose_path = POSTIZ_REPO / "docker-compose.yaml"
    sdk_path = POSTIZ_REPO / "apps" / "sdk" / "src" / "index.ts"
    server_reachable: bool | None = None
    live_error: str | None = None

    if check_live and api_key:
        try:
            with httpx.Client(timeout=5.0) as client:
                r = client.get(f"{base_url}/public/v1/is-connected", headers={"Authorization": api_key})
                server_reachable = r.status_code == 200 and bool(r.json().get("connected", True))
        except Exception as exc:
            server_reachable = False
            live_error = str(exc)

    return {
        "repo_cloned": repo_cloned,
        "repo_path": str(POSTIZ_REPO),
        "skill_installed": (POSTIZ_SKILL_DIR / "SKILL.md").exists(),
        "sdk_path": str(sdk_path) if sdk_path.exists() else None,
        "docker_compose_path": str(compose_path) if compose_path.exists() else None,
        "base_url": base_url,
        "api_key_configured": bool(api_key),
        "api_key_masked": _mask_secret(api_key),
        "server_reachable": server_reachable,
        "live_error": live_error,
        "supported_providers": list(SUPPORTED_PROVIDERS),
        "drafts_dir": str(POSTIZ_DRAFTS_DIR),
        "license": "AGPL-3.0",
    }


def _headers(api_key: str) -> dict[str, str]:
    if not api_key:
        raise ValueError("Postiz API key is not configured. Set POSTIZ_API_KEY or configure in Studio.")
    return {"Authorization": api_key}


def list_postiz_integrations(group: str | None = None) -> dict[str, Any]:
    """List connected social media channels from Postiz `/public/v1/integrations`."""
    base_url, api_key = get_postiz_credentials()
    if not api_key:
        return {"connected": False, "integrations": [], "message": "Configure POSTIZ_API_KEY to fetch live channels."}
    params = {"group": group} if group else None
    with httpx.Client(timeout=15.0) as client:
        resp = client.get(f"{base_url}/public/v1/integrations", headers=_headers(api_key), params=params)
        resp.raise_for_status()
        data = resp.json()
    return {"connected": True, "integrations": data if isinstance(data, list) else data.get("integrations", [])}


def find_postiz_slot(integration_id: str) -> dict[str, Any]:
    """Find next recommended publishing slot via `/public/v1/find-slot/{id}`."""
    base_url, api_key = get_postiz_credentials()
    with httpx.Client(timeout=15.0) as client:
        resp = client.get(f"{base_url}/public/v1/find-slot/{integration_id}", headers=_headers(api_key))
        resp.raise_for_status()
        return resp.json()


def upload_media_to_postiz(file_path: str | Path, *, client: httpx.Client | None = None) -> dict[str, Any]:
    """Upload MP4/PNG/JPG/GIF media asset to Postiz `/public/v1/upload`."""
    base_url, api_key = get_postiz_credentials()
    src = Path(file_path).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Media file does not exist: {src}")

    ext = src.suffix.lower()
    mime_map = {
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".webm": "video/webm",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    mime = mime_map.get(ext, "application/octet-stream")

    def _do(c: httpx.Client) -> dict[str, Any]:
        with src.open("rb") as fh:
            resp = c.post(
                f"{base_url}/public/v1/upload",
                headers=_headers(api_key),
                files={"file": (src.name, fh, mime)},
            )
            resp.raise_for_status()
            return resp.json()

    if client is not None:
        return _do(client)
    with httpx.Client(timeout=120.0) as own:
        return _do(own)


def _default_provider_settings(provider: str, title: str | None = None) -> dict[str, Any]:
    prov = provider.strip().lower()
    if prov == "youtube":
        return {"__type": "youtube", "title": (title or "VersaPyx Video")[:100], "type": "public"}
    if prov in {"tiktok", "tiktok-business"}:
        return {
            "__type": prov,
            "privacy_level": "SELF_ONLY",
            "duet": False,
            "stitch": False,
            "comment": True,
            "autoAddMusic": "no",
            "content_posting_method": "DIRECT_POST",
        }
    if prov in {"instagram", "instagram-standalone"}:
        return {"__type": prov, "post_type": "post"}
    if prov == "x":
        return {"__type": "x", "who_can_reply_post": "everyone"}
    if prov in {"linkedin", "linkedin-page"}:
        return {"__type": prov}
    if prov == "threads":
        return {"__type": "threads"}
    return {"__type": prov}


def build_postiz_post_payload(
    *,
    content: str,
    integrations: list[dict[str, str]],
    media_items: list[dict[str, Any]] | None = None,
    publish_type: str = "draft",
    scheduled_at: str | None = None,
    short_link: bool = False,
    title: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Build a Postiz `/public/v1/posts` CreatePostDto-compatible payload."""
    ptype = publish_type.lower().strip()
    if ptype not in {"draft", "schedule", "now", "update"}:
        raise ValueError(f"Unsupported publish_type: {publish_type}")

    iso_date = scheduled_at or datetime.now(timezone.utc).isoformat()
    posts_arr: list[dict[str, Any]] = []
    for item in integrations:
        iid = str(item.get("id") or item.get("identifier") or "default")
        ident = str(item.get("identifier") or item.get("provider") or "x")
        posts_arr.append(
            {
                "integration": {"id": iid},
                "value": [{"content": content, "image": list(media_items or [])}],
                "settings": _default_provider_settings(ident, title=title),
            }
        )

    return {
        "type": ptype,
        "date": iso_date,
        "shortLink": bool(short_link),
        "tags": [{"value": t, "label": t} for t in (tags or [])],
        "posts": posts_arr,
    }


def list_postiz_posts(start_date: str | None = None, end_date: str | None = None) -> dict[str, Any]:
    """List scheduled/draft posts from live Postiz API (if configured) plus local draft bundles."""
    local_bundles: list[dict[str, Any]] = []
    if POSTIZ_DRAFTS_DIR.is_dir():
        for pf in sorted(POSTIZ_DRAFTS_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:25]:
            try:
                data = json.loads(pf.read_text(encoding="utf-8"))
                data["_bundle_path"] = str(pf)
                local_bundles.append(data)
            except Exception:
                pass

    base_url, api_key = get_postiz_credentials()
    remote_posts: list[Any] = []
    connected = False
    if api_key:
        params: dict[str, str] = {}
        if start_date:
            params["startDate"] = start_date
        if end_date:
            params["endDate"] = end_date
        try:
            with httpx.Client(timeout=15.0) as client:
                r = client.get(f"{base_url}/public/v1/posts", headers=_headers(api_key), params=params)
                if r.status_code == 200:
                    connected = True
                    body = r.json()
                    remote_posts = body.get("posts", body) if isinstance(body, dict) else body
        except Exception:
            pass

    return {"connected": connected, "posts": remote_posts, "local_bundles": local_bundles}


def publish_or_schedule_post(
    content: str,
    *,
    media_paths: list[str | Path] | None = None,
    integration_ids: list[str] | None = None,
    provider_types: list[str] | None = None,
    publish_type: str = "draft",
    scheduled_at: str | None = None,
    short_link: bool = False,
    title: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Publish/schedule via live Postiz `/public/v1/posts` or write a local ready-to-publish Postiz bundle."""
    text = (content or "").strip()
    if not text:
        raise ValueError("Post content must not be empty")

    local_files = [Path(p).resolve() for p in (media_paths or []) if str(p).strip()]
    for mf in local_files:
        if not mf.is_file():
            raise FileNotFoundError(f"Media file not found: {mf}")

    base_url, api_key = get_postiz_credentials()
    targets: list[dict[str, str]] = []
    if integration_ids:
        prov_list = list(provider_types or [])
        for idx, iid in enumerate(integration_ids):
            prov = prov_list[idx] if idx < len(prov_list) else (prov_list[0] if prov_list else "x")
            targets.append({"id": iid, "identifier": prov})
    else:
        for prov in (provider_types or ["youtube"]):
            targets.append({"id": f"local_{prov}", "identifier": prov})

    if api_key and integration_ids:
        with httpx.Client(timeout=120.0) as client:
            uploaded: list[dict[str, Any]] = []
            for mf in local_files:
                up = upload_media_to_postiz(mf, client=client)
                uploaded.append({"id": up.get("id", ""), "path": up.get("path", "")})

            # Resolve real provider identifiers from /integrations when possible
            try:
                ir = client.get(f"{base_url}/public/v1/integrations", headers=_headers(api_key))
                if ir.status_code == 200:
                    by_id = {str(x.get("id")): str(x.get("identifier") or "x") for x in (ir.json() or [])}
                    for t in targets:
                        if t["id"] in by_id:
                            t["identifier"] = by_id[t["id"]]
            except Exception:
                pass

            payload = build_postiz_post_payload(
                content=text,
                integrations=targets,
                media_items=uploaded,
                publish_type=publish_type,
                scheduled_at=scheduled_at,
                short_link=short_link,
                title=title,
                tags=tags,
            )
            resp = client.post(
                f"{base_url}/public/v1/posts",
                headers={**_headers(api_key), "Content-Type": "application/json"},
                json=payload,
            )
            resp.raise_for_status()
            return {"mode": "live", "uploaded_media": uploaded, "payload": payload, "response": resp.json()}

    # Offline local-first bundle mode
    local_media = [{"id": f"local_{i}", "path": str(p)} for i, p in enumerate(local_files, start=1)]
    payload = build_postiz_post_payload(
        content=text,
        integrations=targets,
        media_items=local_media,
        publish_type=publish_type,
        scheduled_at=scheduled_at,
        short_link=short_link,
        title=title,
        tags=tags,
    )
    POSTIZ_DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    bundle_path = POSTIZ_DRAFTS_DIR / f"postiz_bundle_{ts}.json"
    bundle_record = {
        "mode": "offline_bundle",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "title": title,
        "local_media_paths": [str(p) for p in local_files],
        "payload": payload,
    }
    bundle_path.write_text(json.dumps(bundle_record, indent=2), encoding="utf-8")
    return {**bundle_record, "bundle_path": str(bundle_path)}


def delete_postiz_post(post_id: str) -> dict[str, Any]:
    """Delete a scheduled/draft post via Postiz `/public/v1/posts/{id}`."""
    base_url, api_key = get_postiz_credentials()
    with httpx.Client(timeout=15.0) as client:
        resp = client.delete(f"{base_url}/public/v1/posts/{post_id}", headers=_headers(api_key))
        resp.raise_for_status()
        return {"deleted": True, "post_id": post_id}
