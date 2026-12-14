"""Hardware capability detection and adaptive performance profile for FilmCraft 2.0 (Part 13)."""
from __future__ import annotations

import ctypes
import json
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
_HARDWARE_PROBE_CACHE: dict[str, Any] | None = None
_NO_WINDOW_KW: dict[str, Any] = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}


def _fast_glob_exe(base_dir: Path, pattern: str) -> list[Path]:
    """Check root and 1-level subdirs instead of full .rglob over huge tool trees."""
    if not base_dir.is_dir():
        return []
    hits: list[Path] = []
    for p in base_dir.glob(pattern):
        if p.is_file():
            hits.append(p)
    for p in base_dir.glob(f"*/{pattern}"):
        if p.is_file():
            hits.append(p)
    return hits


@dataclass
class HardwareProfile:
    os_name: str
    os_version: str
    arch: str
    cpu_cores_physical: int
    cpu_cores_logical: int
    ram_total_gb: float
    ram_free_gb: float
    disk_free_gb: float
    gpu_name: str | None
    vram_total_mb: int
    vram_free_mb: int
    cuda_available: bool
    cuda_version: str | None
    nvenc_h264: bool
    nvenc_hevc: bool
    python_version: str
    node_version: str | None
    ffmpeg_path: str | None
    ffprobe_path: str | None
    blender_path: str | None
    effectcraft_path: str | None
    filmcraft_bin_path: str | None
    filmcraft_cli_path: str | None
    node_available: bool
    hardware_mode: str  # low-resource | balanced | high-performance
    low_memory_mode: bool
    recommended_concurrency: int
    whisper_device: str
    whisper_compute_type: str
    whisper_model_tier: str
    voice_model_tier: str
    preferred_video_encoder: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _windows_memory_gb() -> tuple[float, float]:
    if platform.system() != "Windows":
        return 8.0, 4.0

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    stat = MEMORYSTATUSEX()
    stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
    gb = 1024.0 ** 3
    return round(stat.ullTotalPhys / gb, 2), round(stat.ullAvailPhys / gb, 2)


def _disk_free_gb() -> float:
    try:
        usage = shutil.disk_usage(str(ROOT_DIR))
        return round(usage.free / (1024.0 ** 3), 2)
    except Exception:
        return 0.0


def _probe_nvidia() -> tuple[str | None, int, int, str | None]:
    smi = shutil.which("nvidia-smi")
    if not smi:
        return None, 0, 0, None
    gpu_name, total_mb, free_mb, cuda_ver = None, 0, 0, None
    try:
        out = subprocess.check_output(
            [smi, "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader,nounits"],
            text=True,
            timeout=5,
            stderr=subprocess.DEVNULL,
            **_NO_WINDOW_KW,
        ).strip()
        if out:
            parts = [p.strip() for p in out.splitlines()[0].split(",")]
            if len(parts) >= 3:
                gpu_name = parts[0]
                total_mb = int(float(parts[1]))
                free_mb = int(float(parts[2]))
    except Exception:
        pass
    try:
        full_out = subprocess.check_output([smi], text=True, timeout=5, stderr=subprocess.DEVNULL, **_NO_WINDOW_KW)
        for token in full_out.split():
            if "CUDA" in token:
                idx = full_out.find("CUDA Version:")
                if idx != -1:
                    cuda_ver = full_out[idx + 13 : idx + 21].strip().split()[0]
                break
    except Exception:
        pass
    return gpu_name, total_mb, free_mb, cuda_ver


def _probe_node_version() -> str | None:
    node = shutil.which("node")
    if not node:
        return None
    try:
        return subprocess.check_output([node, "-v"], text=True, timeout=4, **_NO_WINDOW_KW).strip()
    except Exception:
        return None


def _probe_ffmpeg_encoders(ffmpeg_path: str | None) -> tuple[bool, bool]:
    if not ffmpeg_path:
        return False, False
    try:
        enc_out = subprocess.check_output([ffmpeg_path, "-hide_banner", "-encoders"], text=True, timeout=6, stderr=subprocess.STDOUT, **_NO_WINDOW_KW)
        has_h264_nvenc = "h264_nvenc" in enc_out
        has_hevc_nvenc = "hevc_nvenc" in enc_out
        if has_h264_nvenc:
            test = subprocess.run(
                [ffmpeg_path, "-y", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.1", "-frames:v", "2", "-c:v", "h264_nvenc", "-f", "null", "-"],
                capture_output=True,
                timeout=10,
                **_NO_WINDOW_KW,
            )
            has_h264_nvenc = test.returncode == 0
        if has_hevc_nvenc:
            test2 = subprocess.run(
                [ffmpeg_path, "-y", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.1", "-frames:v", "2", "-c:v", "hevc_nvenc", "-f", "null", "-"],
                capture_output=True,
                timeout=10,
                **_NO_WINDOW_KW,
            )
            has_hevc_nvenc = test2.returncode == 0
        return has_h264_nvenc, has_hevc_nvenc
    except Exception:
        return False, False


def _find_tool(env_var: str, candidates: list[Path], cmd_name: str | None = None) -> str | None:
    env_val = os.environ.get(env_var)
    if env_val:
        p = Path(env_val)
        if not p.is_absolute():
            p = ROOT_DIR / p
        if p.exists():
            return str(p)
    for c in candidates:
        if c.exists():
            return str(c)
    if cmd_name:
        found = shutil.which(cmd_name)
        if found:
            return found
    return None


def _probe_static_hardware(force_refresh: bool = False) -> dict[str, Any]:
    """Probe slow GPU/toolchain capabilities once per process or hydrate safely from HARDWARE_PROFILE.json."""
    global _HARDWARE_PROBE_CACHE
    has_env_override = any(
        os.environ.get(k) for k in ("FFMPEG_PATH", "FFPROBE_PATH", "BLENDER_BIN_PATH", "EFFECTCRAFT_BIN_PATH", "FILMCRAFT_BIN_PATH", "FILMCRAFT_CLI_PATH")
    )
    if _HARDWARE_PROBE_CACHE is not None and not force_refresh and not has_env_override:
        return dict(_HARDWARE_PROBE_CACHE)

    profile_path = ROOT_DIR / "HARDWARE_PROFILE.json"
    if not force_refresh and not has_env_override and profile_path.is_file():
        try:
            saved = json.loads(profile_path.read_text(encoding="utf-8"))
            ffmpeg_saved = saved.get("ffmpeg_path")
            blender_saved = saved.get("blender_path")
            ffmpeg_ok = (ffmpeg_saved is None) or Path(str(ffmpeg_saved)).exists()
            blender_ok = (blender_saved is None) or Path(str(blender_saved)).exists()
            if isinstance(saved, dict) and saved.get("os_name") == platform.system() and ffmpeg_ok and blender_ok:
                cached = {
                    "gpu_name": saved.get("gpu_name"),
                    "vram_total": int(saved.get("vram_total_mb") or 0),
                    "vram_free": int(saved.get("vram_free_mb") or 0),
                    "cuda_ver": saved.get("cuda_version"),
                    "cuda_available": bool(saved.get("cuda_available")),
                    "ffmpeg_path": ffmpeg_saved,
                    "ffprobe_path": saved.get("ffprobe_path"),
                    "nvenc_h264": bool(saved.get("nvenc_h264")),
                    "nvenc_hevc": bool(saved.get("nvenc_hevc")),
                    "node_ver": saved.get("node_version"),
                    "blender_path": blender_saved,
                    "effectcraft_path": saved.get("effectcraft_path"),
                    "filmcraft_bin_path": saved.get("filmcraft_bin_path"),
                    "filmcraft_cli_path": saved.get("filmcraft_cli_path"),
                }
                _HARDWARE_PROBE_CACHE = cached
                return dict(cached)
        except Exception:
            pass

    gpu_name, vram_total, vram_free, cuda_ver = _probe_nvidia()

    cuda_available = False
    try:
        import torch  # type: ignore

        cuda_available = bool(torch.cuda.is_available())
        if cuda_available and not cuda_ver:
            cuda_ver = getattr(torch.version, "cuda", None)
    except Exception:
        cuda_available = False

    ffmpeg_path = shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg"))
    ffprobe_path = shutil.which(os.environ.get("FFPROBE_PATH", "ffprobe"))
    nvenc_h264, nvenc_hevc = _probe_ffmpeg_encoders(ffmpeg_path) if gpu_name else (False, False)
    node_ver = _probe_node_version()

    blender_candidates = _fast_glob_exe(ROOT_DIR / "tools" / "blender", "blender.exe")
    blender_path = _find_tool("BLENDER_BIN_PATH", blender_candidates, "blender")

    ec_candidates = [
        ROOT_DIR / "tools" / "effectcraft" / "effectcraft.exe",
        *_fast_glob_exe(ROOT_DIR / "tools" / "effectcraft", "effectcraft*.exe"),
    ]
    effectcraft_path = _find_tool("EFFECTCRAFT_BIN_PATH", ec_candidates, "effectcraft")
    filmcraft_bin_path = _find_tool("FILMCRAFT_BIN_PATH", [ROOT_DIR / "filmcraft.exe"], "filmcraft")
    filmcraft_cli_path = _find_tool(
        "FILMCRAFT_CLI_PATH",
        [
            ROOT_DIR / "tools" / "filmcraft-cli.exe",
            Path(r"C:\Users\aryan\Downloads\filmcraft---DaVinci-1\target\release\filmcraft-cli.exe"),
            Path(r"C:\Users\aryan\Downloads\filmcraft---DaVinci\target\release\filmcraft-cli.exe"),
        ],
        "filmcraft-cli",
    )

    static_info = {
        "gpu_name": gpu_name,
        "vram_total": vram_total,
        "vram_free": vram_free,
        "cuda_ver": cuda_ver,
        "cuda_available": cuda_available,
        "ffmpeg_path": ffmpeg_path,
        "ffprobe_path": ffprobe_path,
        "nvenc_h264": nvenc_h264,
        "nvenc_hevc": nvenc_hevc,
        "node_ver": node_ver,
        "blender_path": blender_path,
        "effectcraft_path": effectcraft_path,
        "filmcraft_bin_path": filmcraft_bin_path,
        "filmcraft_cli_path": filmcraft_cli_path,
    }
    if not has_env_override:
        _HARDWARE_PROBE_CACHE = static_info
    return dict(static_info)


def detect_hardware(save_profile: bool = False, force_refresh: bool = False) -> HardwareProfile:
    """Detect hardware capabilities, select hardware mode, and optionally write HARDWARE_PROFILE.json."""
    ram_total, ram_free = _windows_memory_gb()
    disk_free = _disk_free_gb()
    st = _probe_static_hardware(force_refresh=bool(force_refresh or save_profile))
    gpu_name = st["gpu_name"]
    vram_total = st["vram_total"]
    vram_free = st["vram_free"]
    cuda_ver = st["cuda_ver"]
    cuda_available = st["cuda_available"]
    ffmpeg_path = st["ffmpeg_path"]
    ffprobe_path = st["ffprobe_path"]
    nvenc_h264 = st["nvenc_h264"]
    nvenc_hevc = st["nvenc_hevc"]
    node_ver = st["node_ver"]
    blender_path = st["blender_path"]
    effectcraft_path = st["effectcraft_path"]
    filmcraft_bin_path = st["filmcraft_bin_path"]
    filmcraft_cli_path = st["filmcraft_cli_path"]

    cpu_logical = os.cpu_count() or 4
    cpu_physical = max(1, cpu_logical // 2)

    # Determine adaptive hardware mode (Part 13)
    if (vram_total >= 8192 and ram_total >= 30.0 and cuda_available):
        hw_mode = "high-performance"
    elif (ram_free < 1.8 or (not cuda_available and ram_total <= 12.0)):
        hw_mode = "low-resource"
    else:
        hw_mode = "balanced"

    low_mem_env = os.environ.get("FILMCRAFT_LOW_MEMORY_MODE", "auto").lower()
    if low_mem_env == "true":
        low_memory_mode = True
    elif low_mem_env == "false":
        low_memory_mode = False
    else:
        low_memory_mode = hw_mode == "low-resource" or ram_free < 2.2 or (0 < vram_total <= 4096)

    env_conc = os.environ.get("FILMCRAFT_RENDER_CONCURRENCY")
    if env_conc and env_conc.isdigit():
        concurrency = max(1, min(8, int(env_conc)))
    elif hw_mode == "low-resource":
        concurrency = 1
    elif hw_mode == "high-performance":
        concurrency = min(4, max(2, cpu_physical // 2))
    else:
        concurrency = 1 if ram_free < 2.0 else 2

    device_pref = os.environ.get("FILMCRAFT_DEVICE", "auto").lower()
    if device_pref == "cpu" or not cuda_available:
        whisper_device = "cpu"
        whisper_compute = "int8"
        whisper_tier = "base" if hw_mode == "low-resource" else "small"
        voice_tier = "piper-cpu"
    else:
        whisper_device = "cuda"
        whisper_compute = "float16" if vram_free >= 1800 else "int8_float16"
        whisper_tier = "medium" if vram_total >= 8192 else "small"
        voice_tier = "kokoro-local" if vram_total >= 3500 else "piper-cpu"

    nvenc_pref = os.environ.get("FILMCRAFT_NVENC", "auto").lower()
    preferred_encoder = "h264_nvenc" if (nvenc_pref != "off" and nvenc_h264) else "libx264"

    profile = HardwareProfile(
        os_name=platform.system(),
        os_version=platform.version(),
        arch=platform.machine(),
        cpu_cores_physical=cpu_physical,
        cpu_cores_logical=cpu_logical,
        ram_total_gb=ram_total,
        ram_free_gb=ram_free,
        disk_free_gb=disk_free,
        gpu_name=gpu_name,
        vram_total_mb=vram_total,
        vram_free_mb=vram_free,
        cuda_available=cuda_available,
        cuda_version=cuda_ver,
        nvenc_h264=nvenc_h264,
        nvenc_hevc=nvenc_hevc,
        python_version=platform.python_version(),
        node_version=node_ver,
        ffmpeg_path=ffmpeg_path,
        ffprobe_path=ffprobe_path,
        blender_path=blender_path,
        effectcraft_path=effectcraft_path,
        filmcraft_bin_path=filmcraft_bin_path,
        filmcraft_cli_path=filmcraft_cli_path,
        node_available=bool(node_ver),
        hardware_mode=hw_mode,
        low_memory_mode=low_memory_mode,
        recommended_concurrency=concurrency,
        whisper_device=whisper_device,
        whisper_compute_type=whisper_compute,
        whisper_model_tier=whisper_tier,
        voice_model_tier=voice_tier,
        preferred_video_encoder=preferred_encoder,
    )
    if save_profile:
        (ROOT_DIR / "HARDWARE_PROFILE.json").write_text(json.dumps(profile.to_dict(), indent=2), encoding="utf-8")
    return profile


def estimate_render_budget(duration_sec: float, resolution: str = "1080p", hw: HardwareProfile | None = None) -> dict[str, Any]:
    """Part 13: Estimate processing time, storage footprint, memory headroom, and API cost before heavy renders."""
    hw = hw or detect_hardware()
    mb_per_min = {"720p": 35.0, "1080p": 75.0, "1440p": 140.0, "4k": 280.0}.get(resolution.lower(), 75.0)
    est_output_mb = round((duration_sec / 60.0) * mb_per_min, 1)
    est_temp_mb = round(est_output_mb * 2.2, 1)
    speed_factor = 0.35 if hw.nvenc_h264 else 1.2
    est_time_sec = round(max(4.0, duration_sec * speed_factor), 1)
    return {
        "duration_sec": duration_sec,
        "resolution": resolution,
        "hardware_mode": hw.hardware_mode,
        "estimated_output_mb": est_output_mb,
        "estimated_temp_storage_mb": est_temp_mb,
        "disk_free_gb": hw.disk_free_gb,
        "storage_sufficient": hw.disk_free_gb * 1024.0 > est_temp_mb + 1024.0,
        "estimated_render_sec": est_time_sec,
        "estimated_api_cost_usd": 0.0,
    }
