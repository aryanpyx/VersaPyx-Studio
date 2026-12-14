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
    assert client.get("/api/media/file", params={"path": str(outside)}).status_code == 404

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
