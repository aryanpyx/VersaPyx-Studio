"""Integration tests for yt-dlp, AutoClip, and Postiz inside VersaPyx Studio."""
from __future__ import annotations

import asyncio
import functools
import json
import os
import shutil
import subprocess
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from engine.hardware import ROOT_DIR
from engine.mcp_server import mcp
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.server import app
from integrations.py.autoclip_bridge import (
    AUTOCLIP_WORKSPACE_DIR,
    autoclip_local_produce,
    list_autoclip_catalog,
    probe_autoclip,
)
from integrations.py.ffmpeg_engine import probe_media
from integrations.py.postiz_bridge import (
    POSTIZ_CONFIG_PATH,
    POSTIZ_DRAFTS_DIR,
    delete_postiz_post,
    list_postiz_integrations,
    probe_postiz,
    publish_or_schedule_post,
)
from integrations.py.unslop_bridge import audit_ui_html
from integrations.py.ytdlp_bridge import download_media, extract_media_info, probe_ytdlp


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def _make_sample_mp4(dst: Path, duration: int = 5) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            _ffmpeg(),
            "-y",
            "-f",
            "lavfi",
            "-t",
            str(duration),
            "-i",
            "testsrc2=size=1280x720:rate=30",
            "-f",
            "lavfi",
            "-t",
            str(duration),
            "-i",
            "sine=frequency=440:sample_rate=48000,volume=0.2",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            str(dst),
        ],
        check=True,
        capture_output=True,
        timeout=45,
    )
    return dst


def test_probes_and_synced_registries() -> None:
    yt_probe = probe_ytdlp()
    assert yt_probe["repo_cloned"] is True
    assert yt_probe["skill_installed"] is True
    assert yt_probe["python_package_version"]
    assert yt_probe["binary_path"] and Path(yt_probe["binary_path"]).exists()
    assert yt_probe["ejs_installed"] is True
    assert yt_probe["ffmpeg_available"] is True
    assert yt_probe["license"] == "Unlicense"

    ac_probe = probe_autoclip()
    assert ac_probe["repo_cloned"] is True
    assert ac_probe["skill_installed"] is True
    assert ac_probe["version"]
    assert {"cinema", "editorial", "news", "street"}.issubset(set(ac_probe["templates"]))
    assert {"youtube_shorts", "instagram_reels", "tiktok", "douyin"}.issubset(set(ac_probe["platforms"]))
    assert ac_probe["license"] == "MIT"

    pz_probe = probe_postiz(check_live=False)
    assert pz_probe["repo_cloned"] is True
    assert pz_probe["skill_installed"] is True
    assert pz_probe["sdk_path"] and Path(pz_probe["sdk_path"]).exists()
    assert pz_probe["docker_compose_path"] and Path(pz_probe["docker_compose_path"]).exists()
    assert {"youtube", "instagram", "tiktok", "x"}.issubset(set(pz_probe["supported_providers"]))
    assert pz_probe["license"] == "AGPL-3.0"

    sreg = load_skill_registry()
    ids = {s["id"] for s in sreg["skills"]}
    assert {"yt-dlp", "autoclip", "postiz"}.issubset(ids)
    assert sreg["total_skills"] >= 212

    tools = json.loads((ROOT_DIR / "TOOL_REGISTRY.json").read_text(encoding="utf-8"))
    for key in ("yt_dlp", "autoclip", "postiz"):
        assert tools["tools"][key]["installed"] is True

    dep = json.loads((ROOT_DIR / "DEPENDENCY_MANIFEST.json").read_text(encoding="utf-8"))
    ext_names = {r["name"] for r in dep.get("extended_repositories", [])}
    assert {"yt-dlp", "AutoClip", "Postiz (gitroomhq/postiz-app)"}.issubset(ext_names)

    lic = json.loads((ROOT_DIR / "LICENSE_REPORT.json").read_text(encoding="utf-8"))
    lic_map = {item["name"]: item["license"] for item in lic.get("extended_repo_licenses", [])}
    assert "Unlicense" in lic_map.get("yt-dlp", "")
    assert "MIT" in lic_map.get("AutoClip", "")
    assert "AGPL-3.0" in lic_map.get("Postiz (gitroomhq/postiz-app)", "")


def test_ytdlp_extract_download_skill_and_api(tmp_path: Path) -> None:
    serve_dir = tmp_path / "serve"
    dl_dir = tmp_path / "downloads"
    sample_mp4 = _make_sample_mp4(serve_dir / "demo_clip.mp4", duration=3)

    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(serve_dir))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/{sample_mp4.name}"
        info = extract_media_info(url)
        assert info["id"]
        assert info["format_count"] >= 1

        dl = download_media(url, output_dir=dl_dir, write_subtitles=False)
        assert dl["ok"] is True
        downloaded = Path(dl["output_path"])
        assert downloaded.is_file() and downloaded.stat().st_size > 5_000

        sk = execute_skill("yt-dlp", {"action": "info", "url": url})
        assert sk["skill"] == "yt-dlp" and sk["format_count"] >= 1

        client = TestClient(app)
        st = client.get("/api/ytdlp/status")
        assert st.status_code == 200 and st.json()["repo_cloned"] is True

        pr = client.post("/api/ytdlp/probe-url", json={"url": url})
        assert pr.status_code == 200 and pr.json()["format_count"] >= 1

        dr = client.post("/api/ytdlp/download", json={"url": url, "output_dir": str(tmp_path / "api_dl"), "write_subtitles": False})
        assert dr.status_code == 200 and Path(dr.json()["output_path"]).is_file()
    finally:
        server.shutdown()
        server.server_close()


def test_autoclip_zero_key_produce_skill_and_api(tmp_path: Path) -> None:
    vid = _make_sample_mp4(tmp_path / "long_talk.mp4", duration=6)
    srt = tmp_path / "long_talk.srt"
    srt.write_text(
        "1\n00:00:00,200 --> 00:00:02,800\nLocal AI video editing workflow\n\n"
        "2\n00:00:03,000 --> 00:00:05,500\nRendering multi-platform publish kits\n",
        encoding="utf-8",
    )

    catalog = list_autoclip_catalog()
    assert len(catalog["templates"]) >= 4
    assert len(catalog["platforms"]) >= 5

    res = autoclip_local_produce(
        vid,
        platforms=["shorts"],
        template="editorial",
        srt_path=srt,
        clip_count=1,
        subtitles=True,
        export_kits=True,
        transcribe=False,
    )
    proj_id = res["project_id"]
    try:
        assert res["ok"] is True
        assert res["llm_calls"] == 0
        assert res["clip_count"] == 1
        out = res["outputs"][0]
        rendered_mp4 = Path(out["video_path"])
        assert rendered_mp4.is_file() and rendered_mp4.stat().st_size > 10_000
        meta = probe_media(rendered_mp4)
        assert any(s["codec_type"] == "video" for s in meta["streams"])
        if out.get("kit_path"):
            kit_zip = Path(out["kit_path"])
            assert kit_zip.is_file()
            with zipfile.ZipFile(kit_zip, "r") as zf:
                assert len(zf.namelist()) >= 1

        sk_cat = execute_skill("autoclip", {"action": "catalog"})
        assert len(sk_cat["templates"]) >= 4

        client = TestClient(app)
        st = client.get("/api/autoclip/status")
        assert st.status_code == 200 and st.json()["repo_cloned"] is True

        prep_resp = client.post("/api/autoclip/prepare", json={"source": str(vid), "srt_path": str(srt), "transcribe": False})
        assert prep_resp.status_code == 200
        pid2 = prep_resp.json()["project_id"]
        try:
            ren_resp = client.post(
                "/api/autoclip/render",
                json={
                    "project_id": pid2,
                    "platforms": ["shorts"],
                    "template": "cinema",
                    "clips": [{"id": "c1", "title": "API Render Cut", "start": 0.5, "end": 3.5}],
                    "export_kits": False,
                },
            )
            assert ren_resp.status_code == 200
            assert ren_resp.json()["clip_count"] == 1
        finally:
            shutil.rmtree(AUTOCLIP_WORKSPACE_DIR / "projects" / pid2, ignore_errors=True)
    finally:
        shutil.rmtree(AUTOCLIP_WORKSPACE_DIR / "projects" / proj_id, ignore_errors=True)


def test_postiz_offline_and_live_mock_api(tmp_path: Path, monkeypatch: Any) -> None:
    vid = _make_sample_mp4(tmp_path / "short_master.mp4", duration=2)
    prev_cfg = POSTIZ_CONFIG_PATH.read_bytes() if POSTIZ_CONFIG_PATH.exists() else None

    state: dict[str, Any] = {"uploaded": [], "created": [], "deleted": [], "auth_headers": []}

    class MockPostizHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, data: Any) -> None:
            raw = json.dumps(data).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            state["auth_headers"].append(self.headers.get("Authorization"))
            if self.path == "/public/v1/is-connected":
                self._send_json(200, {"connected": True})
            elif self.path.startswith("/public/v1/integrations"):
                self._send_json(
                    200,
                    [{"id": "chan_yt_1", "name": "VersaPyx Shorts", "identifier": "youtube", "disabled": False}],
                )
            elif self.path.startswith("/public/v1/posts"):
                self._send_json(200, {"posts": state["created"]})
            else:
                self._send_json(404, {"msg": "not found"})

        def do_POST(self) -> None:
            state["auth_headers"].append(self.headers.get("Authorization"))
            length = int(self.headers.get("Content-Length") or "0")
            body = self.rfile.read(length)
            if self.path == "/public/v1/upload":
                state["uploaded"].append(len(body))
                self._send_json(200, {"id": "media_123", "path": "https://cdn.example.local/short_master.mp4"})
            elif self.path == "/public/v1/posts":
                parsed = json.loads(body.decode("utf-8"))
                created_rec = {"id": "post_999", **parsed}
                state["created"].append(created_rec)
                self._send_json(200, [{"postId": "post_999", "integration": "chan_yt_1"}])
            else:
                self._send_json(404, {"msg": "not found"})

        def do_DELETE(self) -> None:
            state["auth_headers"].append(self.headers.get("Authorization"))
            pid = self.path.rsplit("/", 1)[-1]
            state["deleted"].append(pid)
            self._send_json(200, {"deleted": True})

    offline_bundles: list[Path] = []
    server = ThreadingHTTPServer(("127.0.0.1", 0), MockPostizHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        # 1. Offline bundle mode when unconfigured
        monkeypatch.delenv("POSTIZ_API_KEY", raising=False)
        monkeypatch.delenv("POSTIZ_URL", raising=False)
        if POSTIZ_CONFIG_PATH.exists():
            POSTIZ_CONFIG_PATH.unlink()

        off_res = publish_or_schedule_post(
            "Launch highlight cut",
            media_paths=[vid],
            provider_types=["youtube", "instagram"],
            publish_type="draft",
            title="Launch Highlight",
        )
        assert off_res["mode"] == "offline_bundle"
        assert off_res["payload"]["type"] == "draft"
        assert len(off_res["payload"]["posts"]) == 2
        bpath = Path(off_res["bundle_path"])
        offline_bundles.append(bpath)
        assert bpath.is_file()

        # 2. Live mock Postiz API mode
        monkeypatch.setenv("POSTIZ_URL", f"http://127.0.0.1:{server.server_port}")
        monkeypatch.setenv("POSTIZ_API_KEY", "test_postiz_secret_key")

        live_probe = probe_postiz(check_live=True)
        assert live_probe["server_reachable"] is True
        assert live_probe["api_key_configured"] is True
        assert "test_postiz_secret_key" not in json.dumps(live_probe)

        chans = list_postiz_integrations()
        assert chans["connected"] is True and chans["integrations"][0]["id"] == "chan_yt_1"

        pub = publish_or_schedule_post(
            "Scheduled from VersaPyx Studio",
            media_paths=[vid],
            integration_ids=["chan_yt_1"],
            publish_type="schedule",
            scheduled_at="2026-12-10T12:00:00Z",
            title="Scheduled Short",
        )
        assert pub["mode"] == "live"
        assert state["uploaded"] and state["uploaded"][0] > 1000
        assert state["created"][0]["posts"][0]["settings"]["__type"] == "youtube"
        assert all(h == "test_postiz_secret_key" for h in state["auth_headers"])

        del_res = delete_postiz_post("post_999")
        assert del_res["deleted"] is True and state["deleted"] == ["post_999"]

        # 3. FastAPI routes + skill execution
        client = TestClient(app)
        assert client.get("/api/postiz/status?check_live=true").json()["server_reachable"] is True
        assert client.get("/api/postiz/integrations").json()["integrations"][0]["identifier"] == "youtube"
        assert client.post("/api/postiz/publish", json={"content": ""}).status_code == 422

        api_pub = client.post(
            "/api/postiz/publish",
            json={"content": "API test post", "integration_ids": ["chan_yt_1"], "publish_type": "draft"},
        )
        assert api_pub.status_code == 200 and api_pub.json()["mode"] == "live"

        sk = execute_skill("postiz", {"action": "posts"})
        assert sk["connected"] is True and len(sk["posts"]) >= 1
    finally:
        server.shutdown()
        server.server_close()
        for bp in offline_bundles:
            bp.unlink(missing_ok=True)
        if prev_cfg is None:
            POSTIZ_CONFIG_PATH.unlink(missing_ok=True)
        else:
            POSTIZ_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            POSTIZ_CONFIG_PATH.write_bytes(prev_cfg)


def test_skill_routing_mcp_and_ui_craft() -> None:
    routed = select_skills_for_brief(
        "Download this YouTube podcast with yt-dlp, clip highlights via AutoClip, and schedule to Postiz"
    )
    assert "yt-dlp" in routed
    assert "autoclip" in routed
    assert "postiz" in routed

    tools = {t.name for t in asyncio.run(mcp.list_tools())}
    assert {"ytdlp_media_tool", "autoclip_video_tool", "postiz_social_publish"}.issubset(tools)

    # Keep Studio CSS & TSX panels free of Unslop visual regressions
    assert audit_ui_html(ROOT_DIR / "studio" / "src" / "styles.css")["sign_count"] == 0
    for tsx in ("ClipperHubPanel.tsx", "AudioDeliverPanel.tsx"):
        txt = (ROOT_DIR / "studio" / "src" / "components" / tsx).read_text(encoding="utf-8")
        assert "animate-pulse" not in txt and "animate-bounce" not in txt
        assert "linear-gradient(135deg, #8b5cf6" not in txt
