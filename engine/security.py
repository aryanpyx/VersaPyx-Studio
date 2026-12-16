"""Security utilities: path containment, secret protection, URL SSRF guards, and untrusted SKILL.md scanning."""
from __future__ import annotations

import base64
import ctypes
import ctypes.wintypes as wintypes
import ipaddress
import os
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from engine.hardware import ROOT_DIR

_PROJECT_ID_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,79}$")

_SUSPICIOUS_DOC_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("destructive_rm", re.compile(r"\brm\s+-rf\b", re.IGNORECASE)),
    ("curl_pipe_shell", re.compile(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sh|bash|pwsh|powershell)", re.IGNORECASE)),
    ("invoke_expression", re.compile(r"\b(?:Invoke-Expression|iex)\b", re.IGNORECASE)),
    ("dynamic_eval", re.compile(r"\b(?:eval|exec)\s*\(")),
    ("shell_system", re.compile(r"\bos\.system\s*\(")),
)


def sanitize_project_id(project_id: str) -> str:
    """Validate project_id strictly to prevent path traversal."""
    cleaned = (project_id or "").strip()
    if not _PROJECT_ID_RE.match(cleaned) or ".." in cleaned or cleaned.startswith(".") or cleaned == "_active_project":
        raise ValueError(f"Invalid project_id: {project_id!r}")
    return cleaned


def is_sensitive_path(path: Path) -> bool:
    """Block downloads/reads of credentials, tokens, SQLite databases, and git internals."""
    resolved = path.resolve()
    name = resolved.name.lower()
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        return True
    if any(tok in name for tok in ("secret", "token", "session")) and name.endswith(".json"):
        return True
    if name.endswith((".db", ".db-wal", ".db-shm")):
        return True
    try:
        rel = resolved.relative_to(ROOT_DIR.resolve()).as_posix().lower()
    except ValueError:
        return False
    if rel.startswith(".git/") or rel == ".git":
        return True
    if rel == "cache/postiz_config.json":
        return True
    return False


def resolve_safe_workspace_path(
    raw_path: str | Path,
    *,
    allow_dirs: tuple[Path, ...] | None = None,
    must_exist: bool = False,
    block_sensitive: bool = True,
) -> Path:
    """Resolve raw_path safely inside ROOT_DIR (or restricted subdirectories)."""
    raw_str = str(raw_path or "").strip()
    if not raw_str:
        raise ValueError("Path must not be empty")
    candidate = Path(raw_str)
    if not candidate.is_absolute():
        candidate = ROOT_DIR / candidate
    resolved = candidate.resolve()

    roots = allow_dirs or (ROOT_DIR,)
    if not any(resolved.is_relative_to(r.resolve()) for r in roots):
        raise PermissionError(f"Path outside allowed workspace scope: {raw_path}")
    if block_sensitive and is_sensitive_path(resolved):
        raise PermissionError(f"Access to sensitive file blocked: {resolved.name}")
    if must_exist and not resolved.exists():
        raise FileNotFoundError(f"File not found: {resolved.name}")
    return resolved


def validate_http_url(url: str, *, allow_localhost: bool = True) -> str:
    """Validate remote URLs against safe http(s) schemes and SSRF metadata endpoints."""
    cleaned = (url or "").strip()
    if not cleaned:
        raise ValueError("URL must not be empty")
    parsed = urlparse(cleaned)
    scheme = (parsed.scheme or "").lower()
    if scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported URL scheme '{scheme or 'missing'}': only http/https allowed")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ValueError("URL hostname is missing")
    if host in {"metadata.google.internal", "169.254.169.254"}:
        raise PermissionError("Access to cloud instance metadata endpoints is blocked")
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local:
            raise PermissionError(f"Link-local URL target blocked: {host}")
        if not allow_localhost and (ip.is_loopback or ip.is_private):
            raise PermissionError(f"Private/loopback URL target blocked: {host}")
    except ValueError:
        if not allow_localhost and host in {"localhost"}:
            raise PermissionError("Loopback URL target blocked")
    return cleaned


def mask_secret(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:4]}...{secret[-4:]}"


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


def protect_secret(plaintext: str) -> str:
    """Encrypt secret via Windows DPAPI when available, returning tagged storage string."""
    val = (plaintext or "").strip()
    if not val:
        return ""
    if os.name == "nt":
        try:
            raw = val.encode("utf-8")
            buf = ctypes.create_string_buffer(raw, len(raw))
            blob_in = _DATA_BLOB(len(raw), ctypes.cast(buf, ctypes.POINTER(ctypes.c_byte)))
            blob_out = _DATA_BLOB()
            if ctypes.windll.crypt32.CryptProtectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
                try:
                    encrypted = ctypes.string_at(blob_out.pbData, blob_out.cbData)
                    return "dpapi:" + base64.b64encode(encrypted).decode("ascii")
                finally:
                    ctypes.windll.kernel32.LocalFree(blob_out.pbData)
        except Exception:
            pass
    return "b64:" + base64.b64encode(val.encode("utf-8")).decode("ascii")


def unprotect_secret(stored: str | None) -> str:
    """Decode protected secret from Windows DPAPI, base64 wrapper, or legacy plaintext."""
    raw = (stored or "").strip()
    if not raw:
        return ""
    if raw.startswith("dpapi:") and os.name == "nt":
        try:
            enc = base64.b64decode(raw[6:])
            buf = ctypes.create_string_buffer(enc, len(enc))
            blob_in = _DATA_BLOB(len(enc), ctypes.cast(buf, ctypes.POINTER(ctypes.c_byte)))
            blob_out = _DATA_BLOB()
            if ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
                try:
                    dec = ctypes.string_at(blob_out.pbData, blob_out.cbData)
                    return dec.decode("utf-8")
                finally:
                    ctypes.windll.kernel32.LocalFree(blob_out.pbData)
        except Exception:
            return ""
    if raw.startswith("b64:"):
        try:
            return base64.b64decode(raw[4:]).decode("utf-8")
        except Exception:
            return ""
    return raw


def audit_skill_markdown(skill_md: Path) -> dict[str, Any]:
    """Treat SKILL.md strictly as untrusted documentation input and inspect for hazardous directives."""
    if not skill_md.is_file():
        return {"exists": False, "safe_doc": False, "warnings": ["SKILL.md missing"], "frontmatter": {}}
    text = skill_md.read_text(encoding="utf-8", errors="ignore")
    frontmatter: dict[str, str] = {}
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            for line in parts[1].splitlines():
                if ":" in line and not line.strip().startswith("#"):
                    k, v = line.split(":", 1)
                    frontmatter[k.strip()] = v.strip().strip('"').strip("'")
    warnings: list[str] = []
    for label, pat in _SUSPICIOUS_DOC_PATTERNS:
        if pat.search(text):
            warnings.append(f"Flagged documentation directive pattern: {label}")
    return {
        "exists": True,
        "safe_doc": len(warnings) == 0,
        "warnings": warnings,
        "frontmatter": frontmatter,
    }
