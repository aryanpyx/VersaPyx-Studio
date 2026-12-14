"""Zyphra ZONOS3-Mini adapter, health probe, Rust textnorm bridge, and TTS synthesis client."""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR

ZONOS3_REPO = ROOT_DIR / "integrations" / "repos" / "ZONOS3-Mini"
DEFAULT_SERVER_URL = "http://127.0.0.1:1919"
DEFAULT_HF_MODEL = "hf://Zyphra/ZONOS3-Mini/lm/zonos3_mini"

# Verified against model/src/zonos3/registries/languages.json (44 server codes)
SERVER_LANGUAGE_CODES: tuple[str, ...] = (
    "en_us", "en_gb", "fr_fr", "de", "es", "it", "pt_br", "ja", "cmn", "ko",
    "ar", "bn", "bg", "cs", "da", "nl", "fi", "ka", "el", "gu", "he", "hi",
    "hu", "id", "kn", "ms", "ml", "mr", "no", "or", "pl", "pa", "ro", "ru",
    "sk", "sv", "tl", "ta", "te", "th", "tr", "uk", "ur", "vi",
)

_LANG_ALIAS_MAP: dict[str, str] = {
    "en": "en_us",
    "en-us": "en_us",
    "en_us": "en_us",
    "en-gb": "en_gb",
    "en_gb": "en_gb",
    "en-in": "en_gb",
    "fr": "fr_fr",
    "fr-fr": "fr_fr",
    "fr_fr": "fr_fr",
    "pt": "pt_br",
    "pt-br": "pt_br",
    "pt_br": "pt_br",
    "zh": "cmn",
    "zh-cn": "cmn",
    "cmn": "cmn",
    "hinglish": "hi",
}


def find_zonos3_python() -> Path | None:
    """Return the isolated Python 3.12+ interpreter inside integrations/repos/ZONOS3-Mini/.venv."""
    for rel in (Path(".venv/Scripts/python.exe"), Path(".venv/bin/python")):
        cand = ZONOS3_REPO / rel
        if cand.exists():
            return cand
    return None


def find_ggml_binaries() -> dict[str, str | None]:
    """Locate optional compiled C++/GGML binaries when present."""
    cli_env = os.environ.get("ZONOS3_CLI_BIN")
    srv_env = os.environ.get("ZONOS3_SERVER_BIN")

    def _pick(env_val: str | None, names: tuple[str, ...]) -> str | None:
        if env_val and Path(env_val).exists():
            return str(Path(env_val))
        build_dir = ZONOS3_REPO / "servers" / "ggml" / "build"
        if build_dir.exists():
            for name in names:
                for sub in (build_dir / "Release" / name, build_dir / name):
                    if sub.exists():
                        return str(sub)
        return None

    return {
        "ggml_cli": _pick(cli_env, ("zonos3-cli.exe", "zonos3-cli")),
        "ggml_server": _pick(srv_env, ("zonos3-server.exe", "zonos3-server")),
    }


def map_language_to_zonos3(language: str | None) -> str:
    """Normalize VersaPyx/Whisper language tags to a valid ZONOS3 server language code."""
    if not language:
        return "en_us"
    norm = language.strip().lower()
    if norm in _LANG_ALIAS_MAP:
        return _LANG_ALIAS_MAP[norm]
    norm_us = norm.replace("-", "_")
    if norm_us in SERVER_LANGUAGE_CODES:
        return norm_us
    return "en_us"


def _local_weights_path() -> Path | None:
    """Return an explicit local checkpoint path or cached HF snapshot if present without downloading."""
    env_model = os.environ.get("ZONOS3_MODEL_PATH", "").strip()
    if env_model and not env_model.startswith("hf://"):
        p = Path(env_model)
        if p.exists():
            return p

    local_dir = ROOT_DIR / "models" / "zonos3_mini"
    if local_dir.exists() and any(local_dir.iterdir()):
        return local_dir

    hf_home = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    hub_dir = hf_home / "hub" / "models--Zyphra--ZONOS3-Mini" / "snapshots"
    if hub_dir.exists():
        for snap in sorted(hub_dir.iterdir()):
            if (snap / "lm" / "zonos3_mini").exists() or (snap / "gguf").exists():
                return snap
    return None


def _auth_headers() -> dict[str, str]:
    token = os.environ.get("ZONOS3_ACCESS_TOKEN", "").strip()
    return {"Authorization": f"Bearer {token}"} if token else {}


def check_server_health(server_url: str | None = None, timeout: float = 1.5) -> dict[str, Any] | None:
    """Probe `GET /v2/health` on a running ZONOS3 HTTP server; return JSON dict or None."""
    import socket
    from urllib.parse import urlparse

    base = (server_url or os.environ.get("ZONOS3_SERVER_URL") or DEFAULT_SERVER_URL).rstrip("/")
    parsed = urlparse(base)
    if parsed.hostname and parsed.port:
        try:
            with socket.create_connection((parsed.hostname, parsed.port), timeout=min(0.1, timeout)):
                pass
        except OSError:
            return None

    req = urllib.request.Request(f"{base}/v2/health", headers=_auth_headers(), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if 200 <= resp.status < 300:
                data = json.loads(resp.read().decode("utf-8"))
                return {"url": base, "health": data}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None
    return None


def probe_zonos3(check_python_imports: bool = False) -> dict[str, Any]:
    """Return live availability telemetry for the integrated ZONOS3-Mini repository."""
    py_exe = find_zonos3_python()
    bins = find_ggml_binaries()
    weights = _local_weights_path()
    srv_health = check_server_health(timeout=0.2)

    imports_ok: bool | None = None
    if check_python_imports and py_exe is not None:
        res = subprocess.run(
            [str(py_exe), "-c", "import zonos3, zyphra_textnorm, fusealign_hub; print('ok')"],
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            timeout=25,
        )
        imports_ok = res.returncode == 0

    return {
        "repo_cloned": (ZONOS3_REPO / "model" / "pyproject.toml").exists(),
        "repo_path": str(ZONOS3_REPO),
        "venv_python": str(py_exe) if py_exe else None,
        "venv_ready": py_exe is not None,
        "imports_verified": imports_ok,
        "ggml_cli_path": bins["ggml_cli"],
        "ggml_server_path": bins["ggml_server"],
        "server_url": (os.environ.get("ZONOS3_SERVER_URL") or DEFAULT_SERVER_URL).rstrip("/"),
        "server_healthy": srv_health is not None,
        "weights_ready": weights is not None,
        "weights_path": str(weights) if weights else None,
        "supported_languages_count": len(SERVER_LANGUAGE_CODES),
    }


def run_textnorm_preview(text: str, language: str = "en_us", timeout: float = 20.0) -> str:
    """Normalize text with ZONOS3's Rust `zyphra_textnorm` inside its isolated Python 3.12 venv."""
    py_exe = find_zonos3_python()
    if py_exe is None:
        raise RuntimeError("ZONOS3-Mini isolated Python 3.12 venv not found at integrations/repos/ZONOS3-Mini/.venv")
    lang_code = map_language_to_zonos3(language)
    code = (
        "import json, sys; "
        "from zonos3.tokenizer.textnorm import TTSTextNormalizer; "
        "tn = TTSTextNormalizer(); "
        "payload = json.loads(sys.stdin.read()); "
        "print(tn.normalize(payload['text'], payload['lang']))"
    )
    res = subprocess.run(
        [str(py_exe), "-c", code],
        input=json.dumps({"text": text, "lang": lang_code}),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
        check=True,
    )
    return res.stdout.strip()


def synthesize_via_server(
    text: str,
    out_wav: str | Path,
    language: str = "en_us",
    speaker_ref_wav: str | Path | None = None,
    consent_verified: bool = False,
    seed: int | None = None,
    server_url: str | None = None,
    timeout: float = 90.0,
) -> dict[str, Any]:
    """Call `POST /v2/generate` on a running ZONOS3 HTTP server and write 16-bit WAV output."""
    if speaker_ref_wav and not consent_verified:
        raise PermissionError("Voice cloning requires explicit consent_verified=True.")

    base = (server_url or os.environ.get("ZONOS3_SERVER_URL") or DEFAULT_SERVER_URL).rstrip("/")
    payload: dict[str, Any] = {
        "text": text,
        "language": map_language_to_zonos3(language),
        "stream": False,
        "format": "wav",
    }
    if seed is not None:
        payload["seed"] = int(seed)
    if speaker_ref_wav:
        ref_bytes = Path(speaker_ref_wav).read_bytes()
        payload["speaker_audio_base64"] = base64.b64encode(ref_bytes).decode("ascii")

    headers = {"Content-Type": "application/json", **_auth_headers()}
    req = urllib.request.Request(
        f"{base}/v2/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        wav_bytes = resp.read()
        used_seed = resp.headers.get("X-Seed")

    if len(wav_bytes) < 44 or wav_bytes[:4] != b"RIFF":
        raise RuntimeError(f"ZONOS3 server returned invalid WAV payload ({len(wav_bytes)} bytes)")

    out_path = Path(out_wav)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(wav_bytes)
    return {
        "wav_path": str(out_path.resolve()),
        "backend": "zonos3-http-v2",
        "language": payload["language"],
        "seed": used_seed,
    }


def synthesize_via_reference_cli(
    text: str,
    out_wav: str | Path,
    language: str = "en_us",
    speaker_ref_wav: str | Path | None = None,
    consent_verified: bool = False,
    model_path: str | None = None,
    allow_hf_download: bool = False,
    timeout: float = 300.0,
) -> dict[str, Any]:
    """Run `python -m zonos3.reference` in the isolated Python 3.12 runtime."""
    if speaker_ref_wav and not consent_verified:
        raise PermissionError("Voice cloning requires explicit consent_verified=True.")

    py_exe = find_zonos3_python()
    if py_exe is None:
        raise RuntimeError("ZONOS3-Mini Python 3.12 runtime is not installed.")

    resolved_model = model_path or (str(_local_weights_path()) if _local_weights_path() else None)
    if resolved_model is None:
        if not allow_hf_download:
            raise RuntimeError(
                "No local ZONOS3-Mini weights found (~9 GB hf://Zyphra/ZONOS3-Mini/lm/zonos3_mini). "
                "Start zonos3-server or pass allow_hf_download=True to download lazily."
            )
        resolved_model = DEFAULT_HF_MODEL

    out_path = Path(out_wav).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    req_obj: dict[str, Any] = {
        "text": text,
        "language": map_language_to_zonos3(language),
    }
    if speaker_ref_wav:
        req_obj["speaker_audio_base64"] = base64.b64encode(Path(speaker_ref_wav).read_bytes()).decode("ascii")

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(req_obj, tmp)
        tmp_path = Path(tmp.name)

    try:
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
        res = subprocess.run(
            [str(py_exe), "-m", "zonos3.reference", "--model", resolved_model, "--request", str(tmp_path), "-o", str(out_path)],
            cwd=str(ZONOS3_REPO),
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if res.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"zonos3.reference failed (rc={res.returncode}): {res.stderr.strip() or res.stdout.strip()}")
    finally:
        tmp_path.unlink(missing_ok=True)

    return {
        "wav_path": str(out_path),
        "backend": "zonos3-reference-py312",
        "language": req_obj["language"],
    }


def synthesize_segment_zonos3(
    text: str,
    out_wav: str | Path,
    language: str = "en_us",
    speaker_ref_wav: str | Path | None = None,
    consent_verified: bool = False,
    allow_hf_download: bool = False,
) -> dict[str, Any]:
    """Synthesize speech using ZONOS3 HTTP v2 if live, else GGML CLI, else isolated Python reference."""
    if speaker_ref_wav and not consent_verified:
        raise PermissionError("Voice cloning requires explicit consent_verified=True.")

    if check_server_health(timeout=0.8) is not None:
        return synthesize_via_server(
            text=text,
            out_wav=out_wav,
            language=language,
            speaker_ref_wav=speaker_ref_wav,
            consent_verified=consent_verified,
        )

    bins = find_ggml_binaries()
    weights = _local_weights_path()
    if bins["ggml_cli"] and weights:
        gguf_cand = next(weights.rglob("backbone-*.gguf"), None) if weights.is_dir() else (weights if weights.suffix == ".gguf" else None)
        if gguf_cand:
            out_path = Path(out_wav).resolve()
            out_path.parent.mkdir(parents=True, exist_ok=True)
            cmd = [bins["ggml_cli"], str(gguf_cand), "--tts", text, str(out_path)]
            if speaker_ref_wav:
                cmd.extend(["--clone", str(speaker_ref_wav)])
            subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=180)
            return {
                "wav_path": str(out_path),
                "backend": "zonos3-ggml-cli",
                "language": map_language_to_zonos3(language),
            }

    return synthesize_via_reference_cli(
        text=text,
        out_wav=out_wav,
        language=language,
        speaker_ref_wav=speaker_ref_wav,
        consent_verified=consent_verified,
        allow_hf_download=allow_hf_download,
    )
