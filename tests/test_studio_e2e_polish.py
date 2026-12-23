"""Full-stack software packaging, Antigravity diagnostics, CLI, API, and live Playwright UI checks."""
from __future__ import annotations

import json
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from fastapi.testclient import TestClient

from engine.hardware import ROOT_DIR
from engine.server import app
from integrations.py.unslop_bridge import probe_unslop


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def test_desktop_software_exe_installer_and_antigravity_apis() -> None:
    # 1. Verify desktop EXE, icon, pywebview shell, and Inno Setup installer exist
    assert (ROOT_DIR / "VersaPyxStudio.exe").is_file()
    assert (ROOT_DIR / "assets" / "brand" / "versapyx.ico").is_file()
    assert (ROOT_DIR / "public" / "versapyx.png").is_file()
    assert (ROOT_DIR / "outputs" / "installer" / "VersaPyxStudio-LauncherSetup.exe").is_file()

    chk = subprocess.run(
        [sys.executable, "-m", "engine.desktop_app", "--check"],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    chk_data = json.loads(chk.stdout.strip())
    assert chk_data["ok"] is True
    assert chk_data["pywebview_available"] is True
    assert chk_data["icon_exists"] is True
    assert chk_data.get("icon_ico_exists") is True

    # 1b. Verify real EdgeWebView2 window launches with .ico icon & loads Studio UI (guards against CLR System.Drawing.Icon PNG crash)
    wv_probe = """
import json, os, socket, threading, time, urllib.request
import uvicorn, webview
from engine.desktop_app import _window_icon_arg

icon = _window_icon_arg()
if os.name == 'nt':
    assert icon and icon.lower().endswith('.ico'), f'Expected .ico icon on Windows, got {icon}'

with socket.socket() as s:
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]

config = uvicorn.Config('engine.server:app', host='127.0.0.1', port=port, log_level='warning')
server = uvicorn.Server(config)
t = threading.Thread(target=server.run, daemon=True)
t.start()
for _ in range(40):
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/health', timeout=1) as r:
            if r.status == 200:
                break
    except Exception:
        time.sleep(0.25)

res = {}
win = webview.create_window('VersaPyx Studio', f'http://127.0.0.1:{port}/', width=1280, height=800, background_color='#0f0f10')
def on_loaded():
    time.sleep(1.2)
    try:
        res['topbar'] = win.evaluate_js("document.querySelector('.topbar')?.innerText || ''")
    finally:
        win.destroy()
win.events.loaded += on_loaded
kw = {'gui': 'edgechromium'} if os.name == 'nt' else {}
webview.start(icon=icon, **kw)
server.should_exit = True
t.join(timeout=3.0)
print(json.dumps(res))
"""
    wv_res = subprocess.run(
        [sys.executable, "-c", wv_probe],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        timeout=45,
        check=True,
    )
    wv_payload = json.loads(wv_res.stdout.strip().splitlines()[-1])
    assert "VERSAPYX STUDIO" in wv_payload["topbar"], wv_payload

    # 2. Check TestClient Antigravity + System Capabilities + existing Studio fixes
    client = TestClient(app)

    active = client.get("/api/studio/active")
    assert active.status_code == 200
    data = active.json()
    assert data["mcp_tool_count"] >= 19
    assert {"ytdlp_media_tool", "autoclip_video_tool", "postiz_social_publish", "generate_full_video"}.issubset(
        set(data["mcp_tools"])
    )
    assert data["total_skills"] >= 212

    ag_st = client.get("/api/antigravity/status")
    assert ag_st.status_code == 200
    ag_data = ag_st.json()
    assert ag_data["mcp_config_exists"] is True
    assert ag_data["mcp_tool_count"] >= 19
    assert ag_data["desktop_exe"] and Path(ag_data["desktop_exe"]).is_file()

    mcp_test = client.post("/api/antigravity/test-mcp")
    assert mcp_test.status_code == 200
    mt = mcp_test.json()
    assert mt["ok"] is True
    assert mt["tool_count"] >= 19
    assert mt["skill_count"] >= 212
    assert mt["latency_ms"] >= 0

    caps = client.get("/api/system/capabilities")
    assert caps.status_code == 200
    cp = caps.json()
    assert cp["software"]["desktop_exe"]
    assert cp["software"]["pywebview_ready"] is True
    assert cp["tools"]["versapyx_desktop_app"]["installed"] is True

    # 3. Graceful 404 instead of 500 on missing paths
    assert client.post("/api/timeline/import", json={"video_path": "inputs/definitely_missing_clip_xyz.mp4"}).status_code == 404
    assert client.get("/api/projects/nonexistent_project_xyz/review").status_code == 404

    # 4. Windows case-insensitive path checks & escape protection
    r_dl = client.get("/api/download", params={"path": str(ROOT_DIR / "INSTALLATION_REPORT.md")})
    assert r_dl.status_code == 200

    outside = ROOT_DIR.parent / "_outside_secret.txt"
    assert client.get("/api/media/file", params={"path": str(outside)}).status_code == 403

    # 5. CLI studio subcommand check
    cli_help = subprocess.run(
        [sys.executable, "-m", "engine.cli", "studio", "--help"],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    assert "--port" in cli_help.stdout and "--window" in cli_help.stdout


def test_live_studio_ui_all_workspaces_and_antigravity_in_playwright() -> None:
    dist_idx = ROOT_DIR / "dist" / "index.html"
    assert dist_idx.is_file(), "Production dist/index.html must be built before Playwright UI test"

    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "engine.server:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
        cwd=str(ROOT_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        base_url = f"http://127.0.0.1:{port}"
        ready = False
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"{base_url}/api/health", timeout=1.0) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                time.sleep(0.25)
        assert ready, f"Uvicorn Studio server did not start on {base_url}"

        chrome = probe_unslop().get("chrome_executable")
        js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const opts = {{ headless: true }};
  const chromePath = {json.dumps(chrome)};
  if (chromePath) opts.executablePath = chromePath;
  const browser = await chromium.launch(opts);
  const page = await browser.newPage({{ viewport: {{ width: 1440, height: 900 }} }});
  const errors = [];
  page.on('pageerror', err => errors.push(err.message));

  await page.goto({json.dumps(base_url)}, {{ waitUntil: 'domcontentloaded' }});
  await page.waitForSelector('.topbar', {{ timeout: 15000 }});

  // Walk all 5 Workspaces
  await page.getByRole('button', {{ name: /AI Create/i }}).click();
  await page.waitForSelector('text=CREATIVE PROMPT BRIEF & OUTPUT SPEC', {{ timeout: 8000 }});

  await page.getByRole('button', {{ name: /Shorts & Clip/i }}).click();
  await page.waitForSelector('text=AUTOCLIP ZERO-KEY PRODUCER', {{ timeout: 8000 }});

  await page.getByRole('button', {{ name: /Color & Scopes/i }}).click();
  await page.waitForSelector('text=LIVE VIDEO SCOPES', {{ timeout: 8000 }});

  await page.getByRole('button', {{ name: /Audio & Deliver/i }}).click();
  await page.waitForSelector('text=POSTIZ SOCIAL PUBLISH & SCHEDULER', {{ timeout: 8000 }});

  await page.getByRole('button', {{ name: /Edit NLE/i }}).click();
  await page.waitForSelector('text=NLE TIMELINE', {{ timeout: 8000 }});

  // Open Captions & Titles -> check Framecap Studio + Import/Export controls
  await page.getByRole('button', {{ name: /Captions & Titles/i }}).click();
  await page.waitForSelector('text=Framecap Studio', {{ timeout: 5000 }});

  // Open Antigravity MCP Control Center -> run live MCP Self-Test + switch across 3 tabs
  await page.getByRole('button', {{ name: /Antigravity MCP/i }}).click();
  await page.waitForSelector('text=AVAILABLE MCP TOOLS FOR ANTIGRAVITY', {{ timeout: 5000 }});
  await page.getByRole('button', {{ name: /Run Live MCP Self-Test/i }}).click();
  await page.waitForSelector('text=MCP Handshake Verified', {{ timeout: 10000 }});
  const connectText = await page.locator('.modal-card').innerText();

  await page.getByRole('button', {{ name: /Agent Copilot/i }}).click();
  await page.waitForSelector('text=IN-APP TIMELINE COMMAND', {{ timeout: 5000 }});

  await page.getByRole('button', {{ name: /3\\. Skills/i }}).click();
  await page.waitForSelector('text=SOFTWARE ENGINES & CAPABILITIES', {{ timeout: 5000 }});

  await browser.close();
  console.log(JSON.stringify({{ errors, connectText: connectText.slice(0, 4000) }}));
}})().catch(err => {{ console.error(err); process.exit(1); }});
"""
        res = subprocess.run(
            ["node", "-e", js],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert res.returncode == 0, f"Playwright failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        payload = json.loads(res.stdout.strip().splitlines()[-1])
        assert payload["errors"] == [], payload["errors"]
        assert "MCP Handshake Verified" in payload["connectText"]
        assert "LIVE TOOLS" in payload["connectText"]
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


def test_remotion_props_reset_source_in_and_speed_for_prepared_segments(tmp_path: Path, monkeypatch) -> None:
    """Prepared segments are pre-trimmed from t=0 and pre-speed-ramped, so Remotion props must use 0/1."""
    import agents.rendering_engine as re_mod
    from engine.hardware import detect_hardware
    from engine.models import TimelineClip, TimelineSpec

    src_asset = tmp_path / "source.mp4"
    src_asset.write_bytes(b"src")
    prep_seg = tmp_path / "segments" / "clip-1.mp4"
    prep_seg.parent.mkdir(parents=True, exist_ok=True)
    prep_seg.write_bytes(b"prep" * 2048)
    audio_wav = tmp_path / "audio.wav"
    audio_wav.write_bytes(b"RIFF")

    tl = TimelineSpec(
        project_id="prep-prop-test",
        width=1920,
        height=1080,
        fps=30,
        duration_sec=4.0,
        aspect_ratio="16:9",
        preset_id="event-recap",
        color_preset="high-contrast-event-recap",
        palette={"primary": "#10b981", "accent": "#f97316"},
        typography={"headingFont": "Syne", "bodyFont": "Inter", "safeMarginPct": 7},
        brand_name="VersaPyx",
        clips=[
            TimelineClip(
                clip_id="clip-1",
                scene_id="scene-1",
                track="V1",
                asset_path=str(src_asset),
                asset_kind="video",
                start_sec=0.0,
                duration_sec=4.0,
                source_in_sec=47.0,
                speed=0.85,
            )
        ],
    )
    hw = detect_hardware()

    monkeypatch.setattr(re_mod, "_prepare_clip_worker", lambda args: (args[0].clip_id, str(prep_seg)))

    def _fake_fallback(timeline, segment_map, audio_path, out_mp4, use_nvenc):
        Path(out_mp4).write_bytes(b"mp4" * 2048)

    monkeypatch.setattr(re_mod, "_render_ffmpeg_fallback", _fake_fallback)
    monkeypatch.setattr(re_mod, "transcode_output", lambda src_video, out_path, **kw: Path(src_video))

    res = re_mod.render_project(
        timeline=tl,
        audio_path=audio_wav,
        hw=hw,
        work_dir=tmp_path / "work",
        out_path=tmp_path / "out.mp4",
        use_remotion=False,
    )
    props = json.loads(Path(res["props_path"]).read_text(encoding="utf-8"))
    clip_props = props["clips"][0]
    assert clip_props["preparedSegmentPath"] == str(prep_seg)
    assert clip_props["source_in_sec"] == 0.0
    assert clip_props["speed"] == 1.0
    # Original TimelineSpec stays untouched for .fcproj and UI timeline precision.
    assert tl.clips[0].source_in_sec == 47.0
    assert tl.clips[0].speed == 0.85


def test_ffmpeg_engine_retries_dolby_vision_mov_with_hevc_cuvid(tmp_path: Path, monkeypatch) -> None:
    """When CPU HEVC decode rejects Apple Dolby Vision RPUs, retry with hevc_cuvid + Mobius tone-map."""
    import subprocess
    from integrations.py import ffmpeg_engine as fe

    src = tmp_path / "iphone_dovi.MOV"
    src.write_bytes(b"mov")
    dst = tmp_path / "seg.mp4"

    monkeypatch.setattr(fe, "_ffmpeg_bin", lambda: "ffmpeg")
    monkeypatch.setattr(fe, "probe_media", lambda p: {"format": {"duration": "12.0"}})

    calls: list[list[str]] = []

    def _fake_run(cmd, **kwargs):
        calls.append(list(cmd))
        if len(calls) == 1:
            return subprocess.CompletedProcess(cmd, 239, stdout="", stderr="Multiple Dolby Vision RPUs found")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(fe.subprocess, "run", _fake_run)
    fe.render_clip_segment(src=src, dst=dst, width=1920, height=1080, fps=30, duration_sec=4.0, use_nvenc=True)
    assert len(calls) == 2
    retry_cmd = calls[1]
    assert "-c:v" in retry_cmd and "hevc_cuvid" in retry_cmd
    vf_idx = retry_cmd.index("-vf") + 1
    assert "tonemap=mobius" in retry_cmd[vf_idx]
