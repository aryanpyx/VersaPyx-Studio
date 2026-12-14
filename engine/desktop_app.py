"""Standalone Native Desktop Application Shell (EdgeWebView2 / PyWebView + Embedded FastAPI)."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser
from pathlib import Path
from typing import TextIO

ROOT_DIR = Path(__file__).resolve().parent.parent
ICON_ICO = ROOT_DIR / "assets" / "brand" / "versapyx.ico"
ICON_PNG = ROOT_DIR / "assets" / "brand" / "versapyx_256.png"
DESKTOP_LOG = ROOT_DIR / "logs" / "desktop_app.log"


def _setup_desktop_logging() -> TextIO | None:
    """Ensure pythonw/GUI launches always have valid stdio streams and a rolling log file."""
    DESKTOP_LOG.parent.mkdir(parents=True, exist_ok=True)
    log_fp = open(DESKTOP_LOG, "a", encoding="utf-8", buffering=1)
    if sys.stdout is None:
        sys.stdout = log_fp
    if sys.stderr is None:
        sys.stderr = log_fp
    return log_fp


def _log(msg: str) -> None:
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}\n"
    try:
        DESKTOP_LOG.parent.mkdir(parents=True, exist_ok=True)
        with DESKTOP_LOG.open("a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass


def _ensure_dist_built() -> None:
    dist_idx = ROOT_DIR / "dist" / "index.html"
    if not dist_idx.exists():
        npm_bin = shutil.which("npm") or shutil.which("npm.cmd") or "npm"
        _log("Building VersaPyx Studio production bundle...")
        subprocess.run([npm_bin, "run", "build"], cwd=str(ROOT_DIR), check=True)


def _is_versapyx_backend(port: int, timeout: float = 0.8) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=timeout) as resp:
            if resp.status != 200:
                return False
            data = json.loads(resp.read().decode("utf-8"))
            return isinstance(data, dict) and ("hardware" in data or "status" in data)
    except Exception:
        return False


def _port_is_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _pick_available_port(preferred: int) -> int:
    for candidate in range(preferred, preferred + 20):
        if not _port_is_in_use(candidate):
            return candidate
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _wait_ready(url: str, timeout: float = 25.0) -> bool:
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
        Path(r"C:\Program Files\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    ]
    for browser in candidates:
        if browser.exists():
            subprocess.Popen([str(browser), f"--app={url}", "--window-size=1520,940"])
            return
    webbrowser.open(url)


def _window_icon_arg() -> str | None:
    # WinForms System.Drawing.Icon (used by pywebview on Windows) requires .ico and throws
    # an unhandled CLR ArgumentException if passed a .png file.
    if os.name == "nt":
        return str(ICON_ICO) if ICON_ICO.is_file() else None
    if ICON_PNG.is_file():
        return str(ICON_PNG)
    return str(ICON_ICO) if ICON_ICO.is_file() else None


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
        icon_path = _window_icon_arg()
        try:
            webview.start(icon=icon_path, **kw)
        except TypeError:
            webview.start(**kw)
        return True
    except Exception:
        _log("PyWebView startup failed, falling back to browser window:\n" + traceback.format_exc())
        return False


_POPENS_PATCHED = False


def _suppress_child_console_windows() -> None:
    """Prevent console CLI spawns (ffmpeg/ffprobe/node/librosa) inside pythonw from flashing windows."""
    global _POPENS_PATCHED
    if _POPENS_PATCHED or os.name != "nt":
        return
    _POPENS_PATCHED = True
    no_win = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    new_con = getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010)
    detached = getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
    orig_init = subprocess.Popen.__init__

    def _silent_popen_init(self, *p_args, **p_kwargs):
        flags = int(p_kwargs.get("creationflags", 0) or 0)
        if not (flags & (no_win | new_con | detached)):
            p_kwargs["creationflags"] = flags | no_win
        return orig_init(self, *p_args, **p_kwargs)

    subprocess.Popen.__init__ = _silent_popen_init  # type: ignore[method-assign]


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
                    "icon_exists": ICON_ICO.is_file() if os.name == "nt" else ICON_PNG.is_file(),
                    "icon_ico_exists": ICON_ICO.is_file(),
                    "port": args.port,
                }
            )
        )
        return

    _setup_desktop_logging()
    _suppress_child_console_windows()
    try:
        _ensure_dist_built()
        port = args.port

        # Attach directly if an active VersaPyx Studio backend is already running on the requested port
        if _is_versapyx_backend(port, timeout=0.9):
            app_url = f"http://127.0.0.1:{port}/"
            _log(f"Attaching to running VersaPyx backend on {app_url}")
            if args.browser or not _run_pywebview_window(app_url):
                _open_browser_app_window(app_url)
            return

        if _port_is_in_use(port):
            fallback_port = _pick_available_port(port + 1)
            _log(f"Port {port} occupied by non-VersaPyx process; switching to {fallback_port}")
            port = fallback_port

        app_url = f"http://127.0.0.1:{port}/"
        health_url = f"http://127.0.0.1:{port}/api/health"

        import uvicorn

        config = uvicorn.Config("engine.server:app", host="127.0.0.1", port=port, log_level="warning")
        server = uvicorn.Server(config)
        srv_thread = threading.Thread(target=server.run, daemon=True)
        srv_thread.start()

        if not _wait_ready(health_url, timeout=45.0):
            raise RuntimeError(f"VersaPyx Studio backend failed to start on {app_url}")

        _log(f"Embedded backend ready at {app_url}; launching desktop window")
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
    except Exception:
        _log("Fatal desktop_app startup error:\n" + traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
