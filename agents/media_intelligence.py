"""Agent 02: Media Intelligence Agent.

Inspects raw images, video clips, logos, and audio files using OpenCV, FFprobe, Pillow,
NumPy, and Librosa. Produces structured quality, motion, exposure, framing, duplicate,
and audio metrics without identifying unknown individuals.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

import cv2
import numpy as np
from PIL import Image, ImageOps

from engine.hardware import ROOT_DIR
from engine.models import FaceBox, MediaAssetReport
from integrations.py.ffmpeg_engine import probe_media

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}
AUDIO_EXTS = {".mp3", ".wav", ".aac", ".m4a", ".ogg", ".flac"}
_MEDIA_CACHE_PATH = ROOT_DIR / "cache" / "media_analysis_cache.json"
_ASSET_MEM_CACHE: dict[str, dict[str, Any]] = {}
_ASSET_CACHE_MTIME: int = -1
_CASCADE_SENTINEL = object()
_CACHED_CASCADE: Any = _CASCADE_SENTINEL


def _load_asset_cache() -> None:
    global _ASSET_CACHE_MTIME
    if not _MEDIA_CACHE_PATH.is_file():
        return
    try:
        mt = int(_MEDIA_CACHE_PATH.stat().st_mtime_ns)
        if mt == _ASSET_CACHE_MTIME:
            return
        data = json.loads(_MEDIA_CACHE_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            _ASSET_MEM_CACHE.update(data)
            _ASSET_CACHE_MTIME = mt
    except Exception:
        pass


def _save_asset_cache() -> None:
    global _ASSET_CACHE_MTIME
    try:
        _MEDIA_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        _MEDIA_CACHE_PATH.write_text(json.dumps(_ASSET_MEM_CACHE), encoding="utf-8")
        _ASSET_CACHE_MTIME = int(_MEDIA_CACHE_PATH.stat().st_mtime_ns)
    except Exception:
        pass


def _face_cascade() -> Any | None:
    global _CACHED_CASCADE
    if _CACHED_CASCADE is not _CASCADE_SENTINEL:
        return _CACHED_CASCADE
    if not hasattr(cv2, "CascadeClassifier"):
        _CACHED_CASCADE = None
        return None
    cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    if not cascade_path.exists():
        _CACHED_CASCADE = None
        return None
    _CACHED_CASCADE = cv2.CascadeClassifier(str(cascade_path))
    return _CACHED_CASCADE


def _dhash(bgr: np.ndarray, hash_size: int = 8) -> str:
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (hash_size + 1, hash_size))
    diff = resized[:, 1:] > resized[:, :-1]
    bits = "".join("1" if v else "0" for v in diff.flatten())
    return f"{int(bits, 2):016x}"


def _hamming_hex(h1: str, h2: str) -> int:
    if not h1 or not h2:
        return 64
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def _analyze_frame(bgr: np.ndarray, cascade: Any | None) -> dict:
    h, w = bgr.shape[:2]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    brightness = float(np.mean(gray) / 255.0)
    if brightness < 0.22:
        exp = "underexposed"
    elif brightness > 0.84:
        exp = "overexposed"
    else:
        exp = "balanced"

    # Privacy-preserving face bounding boxes only (no recognition/identification)
    scale = min(1.0, 640.0 / max(1, max(w, h)))
    small = cv2.resize(gray, (max(1, int(w * scale)), max(1, int(h * scale))))
    rects = (
        cascade.detectMultiScale(small, scaleFactor=1.15, minNeighbors=5, minSize=(24, 24))
        if cascade is not None
        else ()
    )
    faces: list[FaceBox] = []
    sh, sw = small.shape[:2]
    for (fx, fy, fw, fh) in rects:
        faces.append(
            FaceBox(
                x=round(float(fx) / max(1, sw), 3),
                y=round(float(fy) / max(1, sh), 3),
                w=round(float(fw) / max(1, sw), 3),
                h=round(float(fh) / max(1, sh), 3),
            )
        )

    if faces:
        cx = float(np.mean([f.x + f.w * 0.5 for f in faces]))
        cy = float(np.mean([f.y + f.h * 0.45 for f in faces]))
    else:
        # Saliency via gradient magnitude center-of-mass
        gx = cv2.Sobel(small, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(small, cv2.CV_32F, 0, 1, ksize=3)
        mag = np.sqrt(gx * gx + gy * gy)
        total = float(np.sum(mag))
        if total > 1e-3:
            ys, xs = np.mgrid[0:sh, 0:sw]
            cx = float(np.sum(xs * mag) / total) / max(1, sw)
            cy = float(np.sum(ys * mag) / total) / max(1, sh)
        else:
            cx, cy = 0.5, 0.5

    return {
        "sharpness": round(sharpness, 2),
        "brightness": round(brightness, 3),
        "exposure": exp,
        "faces": faces,
        "center": (round(max(0.15, min(0.85, cx)), 3), round(max(0.15, min(0.85, cy)), 3)),
        "dhash": _dhash(bgr),
    }


def _orientation(w: int, h: int) -> str:
    if w == 0 or h == 0:
        return "unknown"
    if abs(w - h) / max(w, h) < 0.08:
        return "square"
    return "landscape" if w > h else "portrait"


def analyze_single_asset(path: Path, kind_hint: str | None = None, *, _persist_cache: bool = True) -> MediaAssetReport:
    """Analyze a single image, video, audio, or logo file (stat-cached per mtime+size)."""
    resolved = path.resolve()
    cache_tag = kind_hint if kind_hint in {"logo", "reference"} else ""
    cache_key = f"{resolved}|{cache_tag}"
    stat_sig: tuple[int, int] | None = None
    try:
        st = resolved.stat()
        stat_sig = (int(st.st_mtime_ns), int(st.st_size))
        _load_asset_cache()
        cached = _ASSET_MEM_CACHE.get(cache_key)
        if cached and cached.get("mtime_ns") == stat_sig[0] and cached.get("size") == stat_sig[1]:
            return MediaAssetReport(**cached["report"]).model_copy(deep=True)
    except Exception:
        stat_sig = None

    rep = _analyze_single_asset_uncached(resolved, kind_hint=kind_hint)
    if stat_sig is not None:
        _ASSET_MEM_CACHE[cache_key] = {
            "mtime_ns": stat_sig[0],
            "size": stat_sig[1],
            "report": rep.model_dump(),
        }
        if _persist_cache:
            _save_asset_cache()
    return rep.model_copy(deep=True)


def _analyze_single_asset_uncached(path: Path, kind_hint: str | None = None) -> MediaAssetReport:
    """Uncached OpenCV/FFprobe/Librosa inspection helper."""
    ext = path.suffix.lower()
    asset_id = hashlib.sha1(str(path.resolve()).encode("utf-8")).hexdigest()[:12]
    cascade = _face_cascade()

    if kind_hint == "logo" or ("logos" in path.parts and ext in IMAGE_EXTS):
        kind = "logo"
    elif kind_hint == "reference":
        kind = "reference"
    elif ext in IMAGE_EXTS:
        kind = "image"
    elif ext in VIDEO_EXTS:
        kind = "video"
    elif ext in AUDIO_EXTS:
        kind = "audio"
    else:
        kind = "unknown"

    notes: list[str] = []

    if kind in {"image", "logo"}:
        try:
            with Image.open(path) as im:
                im = ImageOps.exif_transpose(im)
                w, h = im.size
                rgb = np.array(im.convert("RGB"))
            bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
            info = _analyze_frame(bgr, cascade)
            blurry = info["sharpness"] < 35.0 and kind != "logo"
            score = 0.85 if not blurry else 0.35
            if info["exposure"] != "balanced":
                score -= 0.1
                notes.append(f"Exposure: {info['exposure']}")
            if blurry:
                notes.append(f"Low sharpness ({info['sharpness']})")
            return MediaAssetReport(
                asset_id=asset_id,
                path=str(path.resolve()),
                filename=path.name,
                kind=kind,  # type: ignore[arg-type]
                width=w,
                height=h,
                orientation=_orientation(w, h),  # type: ignore[arg-type]
                duration_sec=4.0,
                sharpness_score=info["sharpness"],
                is_blurry=blurry,
                brightness_mean=info["brightness"],
                exposure_status=info["exposure"],
                camera_motion="static",
                faces=info["faces"],
                subject_center=info["center"],
                dhash=info["dhash"],
                quality_score=round(max(0.1, min(1.0, score)), 3),
                usable=not blurry,
                notes=notes,
            )
        except Exception as exc:
            return MediaAssetReport(
                asset_id=asset_id,
                path=str(path.resolve()),
                filename=path.name,
                kind=kind,  # type: ignore[arg-type]
                usable=False,
                quality_score=0.0,
                notes=[f"Image decode error: {exc}"],
            )

    if kind == "video":
        w, h, fps, dur, codec, has_audio = 0, 0, 30.0, 0.0, "", False
        try:
            meta = probe_media(path)
            dur = float(meta.get("format", {}).get("duration") or 0.0)
            for st in meta.get("streams", []):
                if st.get("codec_type") == "video" and w == 0:
                    w = int(st.get("width") or 0)
                    h = int(st.get("height") or 0)
                    codec = str(st.get("codec_name") or "")
                    rfr = st.get("r_frame_rate") or "30/1"
                    num, den = (rfr.split("/") + ["1"])[:2]
                    fps = round(float(num) / max(1.0, float(den)), 3)
                elif st.get("codec_type") == "audio":
                    has_audio = True
        except Exception as exc:
            notes.append(f"FFprobe warning: {exc}")

        cap = cv2.VideoCapture(str(path))
        if not cap.isOpened():
            return MediaAssetReport(
                asset_id=asset_id,
                path=str(path.resolve()),
                filename=path.name,
                kind="video",
                usable=False,
                quality_score=0.0,
                notes=["Unable to open video stream"],
            )

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if dur <= 0 and fps > 0 and total_frames > 0:
            dur = total_frames / fps

        sample_count = min(14, max(3, int(dur * 1.5)))
        step = max(1, total_frames // max(1, sample_count))
        prev_gray = None
        prev_hist = None
        sharpness_vals: list[float] = []
        bright_vals: list[float] = []
        flow_mags: list[float] = []
        flow_dx: list[float] = []
        flow_dy: list[float] = []
        scene_cuts: list[float] = []
        key_moments: list[float] = []
        best_info: dict | None = None
        best_sharp = -1.0

        for idx in range(sample_count):
            f_idx = min(max(0, total_frames - 1), idx * step) if total_frames > 0 else idx * int(fps * 0.5)
            cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
            ok, frame = cap.read()
            if not ok or frame is None:
                continue
            info = _analyze_frame(frame, cascade)
            sharpness_vals.append(info["sharpness"])
            bright_vals.append(info["brightness"])
            if info["sharpness"] > best_sharp:
                best_sharp = info["sharpness"]
                best_info = info

            small_gray = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (240, 135))
            hsv = cv2.cvtColor(cv2.resize(frame, (240, 135)), cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
            cv2.normalize(hist, hist)
            ts = round(f_idx / max(1.0, fps), 2)

            if prev_hist is not None:
                corr = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
                if corr < 0.58:
                    scene_cuts.append(ts)
            if prev_gray is not None:
                flow = cv2.calcOpticalFlowFarneback(prev_gray, small_gray, None, 0.5, 2, 11, 2, 5, 1.1, 0)
                dx = float(np.median(flow[..., 0]))
                dy = float(np.median(flow[..., 1]))
                mag = float(np.mean(np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2)))
                flow_dx.append(dx)
                flow_dy.append(dy)
                flow_mags.append(mag)
                if mag > 1.2 or info["faces"]:
                    key_moments.append(ts)

            prev_gray = small_gray
            prev_hist = hist
        cap.release()

        avg_sharp = float(np.mean(sharpness_vals)) if sharpness_vals else 0.0
        avg_bright = float(np.mean(bright_vals)) if bright_vals else 0.5
        avg_mag = float(np.mean(flow_mags)) if flow_mags else 0.0
        shake_score = float(np.std(flow_dx) + np.std(flow_dy)) if len(flow_dx) > 1 else 0.0

        cam_motion = "static"
        if shake_score > 1.8:
            cam_motion = "handheld"
        elif flow_dx and abs(float(np.mean(flow_dx))) > 1.2:
            cam_motion = "pan"
        elif flow_dy and abs(float(np.mean(flow_dy))) > 1.0:
            cam_motion = "tilt"
        elif avg_mag > 0.7:
            cam_motion = "push"

        audio_rms, audio_peak, sil_ratio = _analyze_audio_track(path) if has_audio else (-60.0, -60.0, 1.0)
        is_blurry = avg_sharp < 30.0
        exp = "underexposed" if avg_bright < 0.22 else ("overexposed" if avg_bright > 0.84 else "balanced")
        q = 0.9 if not is_blurry else 0.35
        if shake_score > 2.2:
            q -= 0.12
            notes.append("Handheld camera shake detected (stabilization recommended)")
        if exp != "balanced":
            q -= 0.08
            notes.append(f"Exposure: {exp}")
        if has_audio and audio_peak > -0.5:
            notes.append("Audio near 0 dBFS clipping")

        return MediaAssetReport(
            asset_id=asset_id,
            path=str(path.resolve()),
            filename=path.name,
            kind="video",
            width=w,
            height=h,
            orientation=_orientation(w, h),  # type: ignore[arg-type]
            duration_sec=round(dur, 3),
            fps=fps,
            has_audio=has_audio,
            codec=codec,
            sharpness_score=round(avg_sharp, 2),
            is_blurry=is_blurry,
            brightness_mean=round(avg_bright, 3),
            exposure_status=exp,  # type: ignore[arg-type]
            camera_motion=cam_motion,  # type: ignore[arg-type]
            shake_score=round(shake_score, 3),
            scene_cuts_sec=scene_cuts,
            faces=best_info["faces"] if best_info else [],
            subject_center=best_info["center"] if best_info else (0.5, 0.5),
            dhash=best_info["dhash"] if best_info else "",
            audio_rms_db=audio_rms,
            audio_peak_db=audio_peak,
            silence_ratio=sil_ratio,
            key_moments_sec=key_moments[:8],
            quality_score=round(max(0.1, min(1.0, q)), 3),
            usable=(not is_blurry and dur > 0.15),
            notes=notes,
        )

    if kind == "audio":
        dur = 0.0
        codec = ""
        try:
            meta = probe_media(path)
            dur = float(meta.get("format", {}).get("duration") or 0.0)
            for st in meta.get("streams", []):
                if st.get("codec_type") == "audio":
                    codec = str(st.get("codec_name") or "")
                    break
        except Exception:
            pass
        rms, peak, sil = _analyze_audio_track(path)
        return MediaAssetReport(
            asset_id=asset_id,
            path=str(path.resolve()),
            filename=path.name,
            kind="audio",
            orientation="audio",
            duration_sec=round(dur, 3),
            has_audio=True,
            codec=codec,
            audio_rms_db=rms,
            audio_peak_db=peak,
            silence_ratio=sil,
            quality_score=0.9 if peak < -0.2 else 0.75,
            usable=dur > 0.2,
            notes=notes,
        )

    return MediaAssetReport(
        asset_id=asset_id,
        path=str(path.resolve()),
        filename=path.name,
        kind="unknown",
        usable=False,
        quality_score=0.0,
        notes=[f"Unsupported file extension: {ext}"],
    )


def _analyze_audio_track(path: Path) -> tuple[float, float, float]:
    try:
        import librosa

        y, _ = librosa.load(str(path), sr=22050, mono=True, duration=15.0)
        if y.size == 0:
            return -60.0, -60.0, 1.0
        rms = float(np.sqrt(np.mean(y * y)))
        peak = float(np.max(np.abs(y)))
        rms_db = round(float(20.0 * np.log10(max(rms, 1e-6))), 2)
        peak_db = round(float(20.0 * np.log10(max(peak, 1e-6))), 2)
        frame_rms = librosa.feature.rms(y=y)[0]
        silence_ratio = round(float(np.mean(frame_rms < 0.015)), 3)
        return rms_db, peak_db, silence_ratio
    except Exception:
        return -24.0, -3.0, 0.2


def scan_workspace_media(extra_dirs: Iterable[Path] | None = None) -> list[MediaAssetReport]:
    """Scan Raw Clips, Raw Images, inputs/*, and optional extra paths, flagging duplicates."""
    search_dirs: list[tuple[Path, str | None]] = [
        (ROOT_DIR / "Raw Videos", "video"),
        (ROOT_DIR / "Raw Clips", "video"),
        (ROOT_DIR / "Raw Images", "image"),
        (ROOT_DIR / "inputs" / "videos", "video"),
        (ROOT_DIR / "inputs" / "images", "image"),
        (ROOT_DIR / "inputs" / "audio", "audio"),
        (ROOT_DIR / "inputs" / "logos", "logo"),
        (ROOT_DIR / "inputs" / "references", "reference"),
    ]
    if extra_dirs:
        for d in extra_dirs:
            search_dirs.append((Path(d), None))

    seen_paths: set[str] = set()
    reports: list[MediaAssetReport] = []
    cache_before = len(_ASSET_MEM_CACHE)
    for folder, hint in search_dirs:
        if not folder.exists():
            continue
        for item in sorted(folder.rglob("*")):
            if not item.is_file():
                continue
            resolved = str(item.resolve())
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
            rep = analyze_single_asset(item, kind_hint=hint, _persist_cache=False)
            reports.append(rep)
    if len(_ASSET_MEM_CACHE) != cache_before:
        _save_asset_cache()

    # Mark near-duplicate visuals via perceptual dHash
    seen_hashes: list[tuple[str, str]] = []
    for rep in reports:
        if rep.kind in {"image", "video"} and rep.dhash:
            dup_of = None
            for prev_id, prev_hash in seen_hashes:
                if _hamming_hex(rep.dhash, prev_hash) <= 4:
                    dup_of = prev_id
                    break
            if dup_of:
                rep.duplicate_of = dup_of
                rep.notes.append(f"Near-duplicate of {dup_of}")
                rep.quality_score = round(max(0.1, rep.quality_score - 0.3), 3)
            else:
                seen_hashes.append((rep.asset_id, rep.dhash))

    return reports


if __name__ == "__main__":
    import json

    reps = scan_workspace_media()
    print(json.dumps([r.model_dump() for r in reps], indent=2))
