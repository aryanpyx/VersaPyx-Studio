"""Standalone Native Desktop Application Shell (EdgeWebView2 / PyWebView + Embedded FastAPI)."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ICON_PNG = ROOT_DIR / "assets" / "brand" / "versapyx_256.png"


def _ensure_dist_built() -> None:
    dist_idx = ROOT_DIR / "dist" / "index.html"
    if not dist_idx.exists():
        print("Building VersaPyx Studio production bundle...")
        subprocess.run(["npm", "run", "build"], cwd=str(ROOT_DIR), shell=True, check=True)


def _wait_ready(url: str, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.25)
    return False


def _open_browser_app_window(url: str) -> None:
    candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    ]
    for browser in candidates:
        if browser.exists():
            subprocess.Popen([str(browser), f"--app={url}", "--window-size=1520,940"])
            return
    webbrowser.open(url)


def _run_pywebview_window(url: str, title: str = "VersaPyx Studio") -> bool:
    try:
        import webview  # type: ignore

        webview.create_window(
            title,
            url,
            width=1520,
            height=940,
            min_size=(1120, 700),
            resizable=True,
            background_color="#0f0f10",
            text_select=True,
        )
        kw = {"gui": "edgechromium"} if os.name == "nt" else {}
        try:
            webview.start(icon=str(ICON_PNG) if ICON_PNG.exists() else None, **kw)
        except TypeError:
            webview.start(**kw)
        return True
    except Exception:
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="VersaPyx Studio Native Desktop Application")
    parser.add_argument("--port", type=int, default=int(os.environ.get("VERSAPYX_PORT", "8420")))
    parser.add_argument("--browser", action="store_true", help="Launch browser --app window instead of native WebView2")
    parser.add_argument("--check", action="store_true", help="Verify desktop runtime readiness and exit cleanly")
    args = parser.parse_args()

    if args.check:
        has_pywebview = False
        try:
            import webview  # noqa: F401
            has_pywebview = True
        except Exception:
            pass
        print(
            json.dumps(
                {
                    "ok": True,
                    "root": str(ROOT_DIR),
                    "dist_built": (ROOT_DIR / "dist" / "index.html").is_file(),
                    "pywebview_available": has_pywebview,
                    "icon_exists": ICON_PNG.is_file(),
                    "port": args.port,
                }
            )
        )
        return

    _ensure_dist_built()
    app_url = f"http://127.0.0.1:{args.port}/"
    health_url = f"http://127.0.0.1:{args.port}/api/health"

    # If external backend daemon is already active, attach native window cleanly without stopping it on exit
    if _wait_ready(health_url, timeout=0.9):
        if args.browser or not _run_pywebview_window(app_url):
            _open_browser_app_window(app_url)
        return

    import uvicorn

    config = uvicorn.Config("engine.server:app", host="127.0.0.1", port=args.port, log_level="warning")
    server = uvicorn.Server(config)
    srv_thread = threading.Thread(target=server.run, daemon=True)
    srv_thread.start()

    if not _wait_ready(health_url, timeout=25.0):
        raise RuntimeError(f"VersaPyx Studio backend failed to start on {app_url}")

    try:
        if not args.browser and _run_pywebview_window(app_url):
            # Native window closed cleanly -> tear down embedded uvicorn server
            server.should_exit = True
            srv_thread.join(timeout=3.0)
            return

        _open_browser_app_window(app_url)
        while srv_thread.is_alive():
            srv_thread.join(timeout=0.5)
    except KeyboardInterrupt:
        server.should_exit = True


if __name__ == "__main__":
    main()
