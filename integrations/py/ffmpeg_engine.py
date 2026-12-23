"""FFmpeg & FFprobe wrapper with NVENC acceleration, CPU fallback, LUTs, stabilization, and proxies."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any


_NO_WINDOW_KW: dict[str, Any] = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}


def _ffmpeg_bin() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def _ffprobe_bin() -> str:
    return shutil.which(os.environ.get("FFPROBE_PATH", "ffprobe")) or "ffprobe"


def probe_media(path: str | Path) -> dict[str, Any]:
    """Return full FFprobe JSON metadata for any video, audio, or image file."""
    cmd = [
        _ffprobe_bin(),
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    out = subprocess.check_output(cmd, text=True, timeout=20, **_NO_WINDOW_KW)
    return json.loads(out)


def aspect_resolution(aspect_ratio: str, resolution: str) -> tuple[int, int]:
    """Compute even-pixel WxH dimensions for aspect_ratio and resolution tier."""
    short_map = {"720p": 720, "1080p": 1080, "1440p": 1440, "4k": 2160}
    short = short_map.get(resolution.lower(), 1080)
    if aspect_ratio == "9:16":
        w = short
        h = int(round(short * 16 / 9))
    elif aspect_ratio == "1:1":
        w = short
        h = short
    else:
        h = short
        w = int(round(short * 16 / 9))
    return (w // 2) * 2, (h // 2) * 2


def generate_proxy(src: str | Path, dst: str | Path, max_width: int = 960) -> Path:
    """Create a fast edit proxy in previews/ without modifying the original file."""
    dst_p = Path(dst)
    dst_p.parent.mkdir(parents=True, exist_ok=True)
    if dst_p.exists() and dst_p.stat().st_size > 1024:
        return dst_p
    cmd = [
        _ffmpeg_bin(),
        "-y",
        "-i",
        str(src),
        "-vf",
        f"scale='min({max_width},iw)':-2",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "26",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-movflags",
        "+faststart",
        str(dst_p),
    ]
    subprocess.run(cmd, check=True, capture_output=True, timeout=120, **_NO_WINDOW_KW)
    return dst_p


def render_clip_segment(
    src: str | Path,
    dst: str | Path,
    width: int,
    height: int,
    fps: int,
    duration_sec: float,
    source_in_sec: float = 0.0,
    asset_kind: str = "video",
    camera_motion: str = "ken-burns-in",
    reframe_center: tuple[float, float] = (0.5, 0.5),
    speed: float = 1.0,
    stabilize: bool = False,
    vf_color: str = "",
    lut_path: str | None = None,
    use_nvenc: bool = False,
) -> Path:
    """Render an individual normalized, reframed, motion-treated, graded clip segment."""
    dst_p = Path(dst)
    dst_p.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = _ffmpeg_bin()
    frames = max(1, int(round(duration_sec * fps)))
    cx, cy = reframe_center
    cx = max(0.15, min(0.85, cx))
    cy = max(0.15, min(0.85, cy))

    vf_parts: list[str] = []

    if asset_kind == "image":
        # High-resolution supersampled Ken Burns without jitter
        pre_w = width * 2
        pre_h = height * 2
        vf_parts.append(
            f"scale={pre_w}:{pre_h}:force_original_aspect_ratio=increase,"
            f"crop={pre_w}:{pre_h}:(iw-{pre_w})*{cx:.3f}:(ih-{pre_h})*{cy:.3f},setsar=1"
        )
        if camera_motion == "ken-burns-out":
            z_expr = f"max(1.0,1.14-0.14*on/{frames})"
            x_expr = f"(iw-iw/zoom)*{cx:.3f}"
            y_expr = f"(ih-ih/zoom)*{cy:.3f}"
        elif camera_motion == "pan-left":
            z_expr = "1.10"
            x_expr = f"(iw-iw/zoom)*(0.75-0.5*on/{frames})"
            y_expr = f"(ih-ih/zoom)*{cy:.3f}"
        elif camera_motion == "pan-right":
            z_expr = "1.10"
            x_expr = f"(iw-iw/zoom)*(0.25+0.5*on/{frames})"
            y_expr = f"(ih-ih/zoom)*{cy:.3f}"
        else:
            z_expr = f"min(1.14,1.0+0.14*on/{frames})"
            x_expr = f"(iw-iw/zoom)*{cx:.3f}"
            y_expr = f"(ih-ih/zoom)*{cy:.3f}"

        vf_parts.append(f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={width}x{height}:fps={fps}")
        in_args = ["-loop", "1", "-t", f"{duration_sec:.3f}", "-i", str(src)]
    else:
        if stabilize:
            vf_parts.append("deshake")
        if abs(speed - 1.0) > 0.02:
            vf_parts.append(f"setpts={1.0 / speed:.4f}*PTS")
        # Smart face/subject-centered crop & scale
        vf_parts.append(
            f"scale='max({width},iw*{height}/ih)':'max({height},ih*{width}/iw)':force_original_aspect_ratio=increase,"
            f"crop={width}:{height}:(iw-{width})*{cx:.3f}:(ih-{height})*{cy:.3f},setsar=1,fps={fps}"
        )
        try:
            src_dur = float(probe_media(src).get("format", {}).get("duration") or 0.0)
        except Exception:
            src_dur = 0.0
        needed_src = duration_sec * speed
        start_in = max(0.0, source_in_sec)
        if src_dur > 0.0 and (src_dur - start_in) < (needed_src - 0.05):
            if src_dur >= needed_src - 0.05:
                in_args = ["-ss", "0.000", "-t", f"{needed_src:.3f}", "-i", str(src)]
            else:
                # Loop source seamlessly so short video assets always fill requested timeline slots
                in_args = ["-stream_loop", "-1", "-i", str(src)]
        else:
            in_args = ["-ss", f"{start_in:.3f}", "-t", f"{needed_src:.3f}", "-i", str(src)]

    if vf_color:
        vf_parts.append(vf_color)
    if lut_path and Path(lut_path).exists():
        escaped = str(Path(lut_path)).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        vf_parts.append(f"lut3d=file='{escaped}'")
    vf_parts.append("format=yuv420p")

    v_filter = ",".join(vf_parts)
    encoder_args = (
        ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "20"]
        if use_nvenc
        else ["-c:v", "libx264", "-preset", "fast", "-crf", "18"]
    )
    cmd = [
        ffmpeg,
        "-y",
        *in_args,
        "-vf",
        v_filter,
        "-t",
        f"{duration_sec:.3f}",
        "-an",
        *encoder_args,
        str(dst_p),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, **_NO_WINDOW_KW)
    if res.returncode != 0 and ("Dolby Vision" in res.stderr or "Error processing packet in decoder" in res.stderr or Path(src).suffix.lower() == ".mov"):
        # Retry Apple iPhone Dolby Vision / HLG HEVC clips via CUVID hardware decoder + Mobius SDR tone-mapping
        dovi_in = ["-c:v", "hevc_cuvid", *in_args]
        dovi_vf = v_filter.replace(
            ",format=yuv420p",
            ",zscale=t=linear:npl=120,tonemap=mobius,zscale=p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p",
        )
        dovi_cmd = [
            ffmpeg,
            "-y",
            *dovi_in,
            "-vf",
            dovi_vf,
            "-t",
            f"{duration_sec:.3f}",
            "-an",
            *encoder_args,
            str(dst_p),
        ]
        res = subprocess.run(dovi_cmd, capture_output=True, text=True, timeout=180, **_NO_WINDOW_KW)
    if res.returncode != 0 and use_nvenc:
        # Automatic CPU fallback
        cmd = [
            ffmpeg,
            "-y",
            *in_args,
            "-vf",
            v_filter,
            "-t",
            f"{duration_sec:.3f}",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            str(dst_p),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=180, **_NO_WINDOW_KW)
    elif res.returncode != 0:
        raise RuntimeError(f"FFmpeg clip render failed: {res.stderr[-600:]}")
    return dst_p


def transcode_output(
    src_video: str | Path,
    out_path: str | Path,
    fmt: str = "mp4-h264",
    fps: int = 30,
    width: int | None = None,
    height: int | None = None,
    use_nvenc: bool = False,
) -> Path:
    """Export final video in MP4 H.264, MP4 H.265, WebM, GIF, or PNG sequence."""
    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = _ffmpeg_bin()
    fmt_l = fmt.lower()

    scale_vf = f"scale={width}:{height}:flags=lanczos," if (width and height) else ""

    if fmt_l in {"mp4", "h264", "mp4-h264"}:
        v_enc = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "19"] if use_nvenc else ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]
        cmd = [ffmpeg, "-y", "-i", str(src_video), "-vf", f"{scale_vf}format=yuv420p", "-r", str(fps), *v_enc, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_p)]
    elif fmt_l in {"hevc", "h265", "mp4-h265"}:
        v_enc = ["-c:v", "hevc_nvenc", "-preset", "p5", "-cq", "21"] if use_nvenc else ["-c:v", "libx265", "-preset", "medium", "-crf", "22"]
        cmd = [ffmpeg, "-y", "-i", str(src_video), "-vf", f"{scale_vf}format=yuv420p", "-r", str(fps), *v_enc, "-c:a", "aac", "-b:a", "192k", "-tag:v", "hvc1", "-movflags", "+faststart", str(out_p)]
    elif fmt_l == "webm":
        cmd = [ffmpeg, "-y", "-i", str(src_video), "-vf", f"{scale_vf}format=yuv420p", "-r", str(fps), "-c:v", "libvpx-vp9", "-crf", "28", "-b:v", "0", "-c:a", "libopus", "-b:a", "128k", str(out_p)]
    elif fmt_l == "gif":
        cmd = [
            ffmpeg,
            "-y",
            "-i",
            str(src_video),
            "-vf",
            f"{scale_vf}fps={min(24, fps)},split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            str(out_p),
        ]
    elif fmt_l in {"png", "png-sequence"}:
        out_p.mkdir(parents=True, exist_ok=True)
        pattern = out_p / "frame_%05d.png"
        cmd = [ffmpeg, "-y", "-i", str(src_video), "-vf", f"{scale_vf}fps={fps}", str(pattern)]
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300, **_NO_WINDOW_KW)
        return out_p
    else:
        raise ValueError(f"Unsupported export format: {fmt}")

    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300, **_NO_WINDOW_KW)
    if res.returncode != 0 and use_nvenc and fmt_l in {"mp4", "h264", "mp4-h264", "hevc", "h265", "mp4-h265"}:
        return transcode_output(src_video, out_path, fmt=fmt, fps=fps, width=width, height=height, use_nvenc=False)
    if res.returncode != 0:
        raise RuntimeError(f"Export failed ({fmt}): {res.stderr[-600:]}")
    return out_p
