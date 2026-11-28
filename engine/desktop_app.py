"""Standalone Desktop App Launcher for VersaPyx Studio."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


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
            time.sleep(0.35)
    return False


def _open_app_window(url: str) -> None:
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


def main() -> None:
    _ensure_dist_built()
    import uvicorn

    port = int(os.environ.get("VERSAPYX_PORT", "8420"))
    app_url = f"http://127.0.0.1:{port}/"
    health_url = f"http://127.0.0.1:{port}/api/health"

    # If server already running, simply open app window
    if _wait_ready(health_url, timeout=1.2):
        _open_app_window(app_url)
        return

    def _launch_after_boot() -> None:
        if _wait_ready(health_url, timeout=25.0):
            _open_app_window(app_url)

    threading.Thread(target=_launch_after_boot, daemon=True).start()
    uvicorn.run("engine.server:app", host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    main()
