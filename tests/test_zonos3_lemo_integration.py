"""Integration tests for Zyphra ZONOS3-Mini and Lemo-Opuscar in VersaPyx Studio."""
from __future__ import annotations

import http.server
import io
import json
import threading
import wave
from pathlib import Path

import pytest

from engine.hardware import ROOT_DIR
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.voice.engine import VoiceEngine
from engine.voice.registry import VOICE_MODEL_CATALOG, load_voice_registry
from integrations.py.lemo_opuscar import list_styles, probe_lemo_opuscar, search_styles
from integrations.py.zonos3_client import map_language_to_zonos3, probe_zonos3


def _make_valid_wav_bytes(sample_rate: int = 44100, duration_sec: float = 0.25) -> bytes:
    buf = io.BytesIO()
    n_samples = int(sample_rate * duration_sec)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_samples)
    return buf.getvalue()


def test_lemo_opuscar_probe_and_100_styles() -> None:
    probe = probe_lemo_opuscar()
    assert probe["repo_cloned"] is True
    assert probe["style_count"] >= 99
    assert probe["node_modules_installed"] is True
    assert probe["core_scripts_present"] is True
    assert probe["venv_python"] and Path(probe["venv_python"]).exists()
    assert probe["playwright_chrome"] and Path(probe["playwright_chrome"]).exists()

    styles = list_styles()
    assert len(styles) == probe["style_count"]
    slugs = {s["slug"] for s in styles}
    assert {"blueprint", "dark-keynote", "ink-wash", "dataviz"}.issubset(slugs)

    matches = search_styles("blueprint")
    assert matches and matches[0]["slug"] == "blueprint"


def test_lemo_opuscar_still_render(tmp_path: Path) -> None:
    demo_dir = tmp_path / "demo_card"
    demo_dir.mkdir(parents=True)
    (demo_dir / "index.html").write_text(
        (
            "<!doctype html><html><body style='margin:0'>"
            "<canvas id='c' width='1280' height='720'></canvas>"
            "<script>"
            "const ctx = document.getElementById('c').getContext('2d');"
            "window.DUR = 1.0;"
            "window.render = (t) => { ctx.fillStyle='#102a1d'; ctx.fillRect(0,0,1280,720);"
            "ctx.fillStyle='#d4af37'; ctx.fillRect(100+t*200, 200, 320, 120); };"
            "window.READY = true;"
            "</script></body></html>"
        ),
        encoding="utf-8",
    )
    out_dir = tmp_path / "stills"
    res = execute_skill(
        "lemo-opuscar",
        {
            "action": "render_stills",
            "demo_dir": str(demo_dir),
            "times": [0.25],
            "out_dir": str(out_dir),
            "size": "1280x720",
        },
    )
    still = Path(res["stills"][0])
    assert still.exists() and still.stat().st_size > 1000


def test_zonos3_probe_languages_and_registry() -> None:
    probe = probe_zonos3(check_python_imports=True)
    assert probe["repo_cloned"] is True
    assert probe["venv_ready"] is True
    assert probe["imports_verified"] is True
    assert probe["supported_languages_count"] == 44

    assert map_language_to_zonos3("en") == "en_us"
    assert map_language_to_zonos3("en-in") == "en_gb"
    assert map_language_to_zonos3("zh") == "cmn"
    assert map_language_to_zonos3("hi") == "hi"
    assert map_language_to_zonos3("fr") == "fr_fr"

    assert "zonos3-mini" in VOICE_MODEL_CATALOG
    meta = VOICE_MODEL_CATALOG["zonos3-mini"]
    assert meta["code_license"] == "MIT"
    assert meta["weights_license"] == "MIT"
    assert meta["commercial_ok"] is True

    reg = load_voice_registry(refresh=True)
    assert "zonos3-mini" in reg["models"]

    providers = {p["id"]: p for p in VoiceEngine().available_providers()}
    assert providers["zonos3-mini"]["repo_cloned"] is True
    assert providers["zonos3-mini"]["package_installed"] is True


def test_zonos3_rust_textnorm_live() -> None:
    res = execute_skill(
        "zonos3-mini",
        {"action": "textnorm", "text": "Meet at 3:30 PM for $42.", "language": "en_us"},
    )
    norm = res["normalized_text"].lower()
    assert "three" in norm or "forty" in norm or "dollar" in norm


def test_zonos3_http_v2_and_consent_gate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    wav_payload = _make_valid_wav_bytes()

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return None

        def do_GET(self) -> None:
            if self.path == "/v2/health":
                body = json.dumps({"status": "ok"}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_response(404)
            self.end_headers()

        def do_POST(self) -> None:
            if self.path == "/v2/generate":
                length = int(self.headers.get("Content-Length", "0"))
                _ = self.rfile.read(length)
                self.send_response(200)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("X-Seed", "42")
                self.send_header("Content-Length", str(len(wav_payload)))
                self.end_headers()
                self.wfile.write(wav_payload)
                return
            self.send_response(404)
            self.end_headers()

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        monkeypatch.setenv("ZONOS3_SERVER_URL", f"http://127.0.0.1:{port}")
        eng = VoiceEngine()
        with pytest.raises(PermissionError):
            eng.synthesize_segment(
                "Unauthorized clone",
                tmp_path / "denied.wav",
                provider="zonos3-mini",
                speaker_ref_wav="ref.wav",
                consent_verified=False,
            )

        out_wav = tmp_path / "ok.wav"
        meta = eng.synthesize_segment(
            "Hello from VersaPyx Zonos3 bridge.",
            out_wav,
            provider="zonos3-mini",
            language="en",
        )
        assert out_wav.exists() and out_wav.stat().st_size > 1000
        assert meta["provider_used"] == "zonos3-mini"
    finally:
        srv.shutdown()
        srv.server_close()


def test_zonos3_graceful_fallback_without_weights_or_server(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("ZONOS3_SERVER_URL", "http://127.0.0.1:59999")
    monkeypatch.delenv("ZONOS3_MODEL_PATH", raising=False)
    out_wav = tmp_path / "fallback.wav"
    with pytest.warns(RuntimeWarning):
        meta = VoiceEngine().synthesize_segment(
            "Graceful fallback verification.",
            out_wav,
            provider="zonos3-mini",
            language="en",
        )
    assert out_wav.exists() and out_wav.stat().st_size > 1000
    assert meta["provider_used"] in {"kokoro", "windows-sapi-offline"}


def test_skill_routing_and_synced_registries() -> None:
    routed = select_skills_for_brief(
        "Build a blueprint procedural film using lemo-opuscar and zonos3 voice clone",
        has_speech=True,
    )
    assert "lemo-opuscar" in routed
    assert "zonos3-mini" in routed

    sreg = load_skill_registry()
    ids = {s["id"] for s in sreg["skills"]}
    assert "lemo-opuscar" in ids
    assert "zonos3-mini" in ids
    assert sreg["specialized_2_0_count"] == 150
    assert sreg["total_skills"] >= 207

    models = json.loads((ROOT_DIR / "MODEL_REGISTRY.json").read_text(encoding="utf-8"))
    assert "zonos3-mini" in models["voice_models"]
    assert models["voice_models"]["zonos3-mini"]["repo_cloned"] is True
    assert models["voice_models"]["zonos3-mini"]["package_installed"] is True

    tools = json.loads((ROOT_DIR / "TOOL_REGISTRY.json").read_text(encoding="utf-8"))
    assert tools["tools"]["lemo_opuscar"]["installed"] is True
    assert tools["tools"]["zonos3_mini"]["installed"] is True

    dep = json.loads((ROOT_DIR / "DEPENDENCY_MANIFEST.json").read_text(encoding="utf-8"))
    ext_names = {r["name"] for r in dep.get("extended_repositories", [])}
    assert {"Zyphra ZONOS3-Mini", "Lemo-Opuscar"}.issubset(ext_names)

    lic = json.loads((ROOT_DIR / "LICENSE_REPORT.json").read_text(encoding="utf-8"))
    assert "zonos3-mini" in lic["voice_model_licenses"]
    assert len(lic.get("extended_repo_licenses", [])) >= 2
