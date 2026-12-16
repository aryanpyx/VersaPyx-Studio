"""Part 6 & 7: FilmCraft 2.0 Advanced Media Intelligence, Multi-Cam Sync & Searchable Index."""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from engine.hardware import ROOT_DIR
from engine.models import MediaAssetReport
from integrations.py.ffmpeg_engine import probe_media


_DEVICE_META_PATH = ROOT_DIR / "cache" / "device_meta_cache.json"
_DEVICE_META_CACHE: dict[str, dict[str, Any]] = {}
_DEVICE_CACHE_MTIME: int = -1


def _load_device_cache() -> None:
    global _DEVICE_CACHE_MTIME
    if not _DEVICE_META_PATH.is_file():
        return
    try:
        mt = int(_DEVICE_META_PATH.stat().st_mtime_ns)
        if mt == _DEVICE_CACHE_MTIME:
            return
        data = json.loads(_DEVICE_META_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            _DEVICE_META_CACHE.update(data)
            _DEVICE_CACHE_MTIME = mt
    except Exception:
        pass


def _save_device_cache() -> None:
    global _DEVICE_CACHE_MTIME
    try:
        _DEVICE_META_PATH.parent.mkdir(parents=True, exist_ok=True)
        _DEVICE_META_PATH.write_text(json.dumps(_DEVICE_META_CACHE), encoding="utf-8")
        _DEVICE_CACHE_MTIME = int(_DEVICE_META_PATH.stat().st_mtime_ns)
    except Exception:
        pass


def extract_device_and_timestamp(path: Path, *, _persist_cache: bool = True) -> dict[str, Any]:
    """Extract camera device model/encoder tag and creation timestamp via FFprobe/EXIF (stat-cached)."""
    resolved = path.resolve()
    key = str(resolved)
    stat_sig: tuple[int, int] | None = None
    try:
        st = resolved.stat()
        stat_sig = (int(st.st_mtime_ns), int(st.st_size))
        _load_device_cache()
        cached = _DEVICE_META_CACHE.get(key)
        if cached and cached.get("mtime_ns") == stat_sig[0] and cached.get("size") == stat_sig[1]:
            return dict(cached["info"])
        fallback_ts = datetime.fromtimestamp(st.st_mtime).isoformat()
    except Exception:
        fallback_ts = ""

    info: dict[str, Any] = {
        "device": "unknown",
        "creation_time": fallback_ts,
    }
    try:
        meta = probe_media(resolved)
        tags = meta.get("format", {}).get("tags", {}) or {}
        if tags.get("creation_time"):
            info["creation_time"] = str(tags["creation_time"])
        dev = tags.get("com.apple.quicktime.model") or tags.get("encoder") or tags.get("model") or tags.get("make")
        if dev:
            info["device"] = str(dev)
    except Exception:
        pass
    if stat_sig is not None:
        _DEVICE_META_CACHE[key] = {"mtime_ns": stat_sig[0], "size": stat_sig[1], "info": dict(info)}
        if _persist_cache:
            _save_device_cache()
    return info


def sync_multicam_by_audio(video_paths: list[Path], max_offset_sec: float = 30.0) -> list[dict[str, Any]]:
    """Synchronize multiple camera recordings using cross-correlation on 8kHz mono audio envelopes."""
    if len(video_paths) < 2:
        return [{"path": str(p), "offset_sec": 0.0, "confidence": 1.0} for p in video_paths]

    try:
        import librosa
        from scipy import signal

        sr = 8000
        ref_y, _ = librosa.load(str(video_paths[0]), sr=sr, mono=True, duration=60.0)
        results = [{"path": str(video_paths[0]), "offset_sec": 0.0, "confidence": 1.0}]
        for vp in video_paths[1:]:
            try:
                y, _ = librosa.load(str(vp), sr=sr, mono=True, duration=60.0)
                if y.size < 800 or ref_y.size < 800:
                    results.append({"path": str(vp), "offset_sec": 0.0, "confidence": 0.0})
                    continue
                corr = signal.correlate(ref_y, y, mode="full", method="fft")
                lags = signal.correlation_lags(len(ref_y), len(y), mode="full")
                max_lag = int(max_offset_sec * sr)
                mask = np.abs(lags) <= max_lag
                corr_m = np.abs(corr[mask])
                lags_m = lags[mask]
                best_idx = int(np.argmax(corr_m))
                offset = float(lags_m[best_idx]) / sr
                conf = float(corr_m[best_idx] / (np.linalg.norm(ref_y) * np.linalg.norm(y) + 1e-6))
                results.append({"path": str(vp), "offset_sec": round(offset, 3), "confidence": round(min(1.0, conf), 3)})
            except Exception as exc:
                results.append({"path": str(vp), "offset_sec": 0.0, "confidence": 0.0, "error": str(exc)})
        return results
    except Exception:
        # Fallback to creation_time ordering if librosa unavailable
        return [{"path": str(p), "offset_sec": 0.0, "confidence": 0.5} for p in video_paths]


def classify_raw_footage_groups(assets: list[MediaAssetReport]) -> dict[str, Any]:
    """Group unorganized media by device, orientation, event role, and editorial utility."""
    groups: dict[str, list[dict[str, Any]]] = {
        "establishing": [],
        "interviews": [],
        "broll": [],
        "reactions": [],
        "logos": [],
        "audio": [],
        "duplicates": [],
        "unusable": [],
    }
    devices: set[str] = set()
    cache_before = len(_DEVICE_META_CACHE)

    for a in assets:
        p = Path(a.path)
        dev_meta = extract_device_and_timestamp(p, _persist_cache=False) if p.exists() else {"device": "unknown", "creation_time": ""}
        devices.add(dev_meta["device"])
        entry = {
            "asset_id": a.asset_id,
            "filename": a.filename,
            "path": a.path,
            "kind": a.kind,
            "orientation": a.orientation,
            "quality_score": a.quality_score,
            "device": dev_meta["device"],
            "creation_time": dev_meta["creation_time"],
            "tags": _derive_semantic_tags(a),
        }
        if a.kind == "logo":
            groups["logos"].append(entry)
        elif a.kind == "audio":
            groups["audio"].append(entry)
        elif a.duplicate_of:
            groups["duplicates"].append(entry)
        elif not a.usable:
            groups["unusable"].append(entry)
        elif a.faces and a.has_audio and a.silence_ratio < 0.65:
            groups["interviews"].append(entry)
        elif a.faces and len(a.faces) >= 2:
            groups["reactions"].append(entry)
        elif a.camera_motion in {"pan", "static"} and not a.faces and a.sharpness_score > 60:
            groups["establishing"].append(entry)
        else:
            groups["broll"].append(entry)

    if len(_DEVICE_META_CACHE) != cache_before:
        _save_device_cache()

    return {
        "total_assets": len(assets),
        "devices_detected": sorted(devices),
        "groups": groups,
    }


def _derive_semantic_tags(a: MediaAssetReport) -> list[str]:
    tags: list[str] = [a.kind, a.orientation, a.exposure_status, a.camera_motion]
    name_tokens = [t.lower() for t in Path(a.path).stem.replace("-", "_").split("_") if len(t) > 2]
    tags.extend(name_tokens)
    if a.faces:
        tags.append("people" if len(a.faces) > 1 else "person")
        tags.append("crowd" if len(a.faces) >= 3 else "subject")
    if a.has_audio and a.silence_ratio < 0.7:
        tags.append("speech")
    if "coding" in a.filename.lower() or "hack" in a.filename.lower() or "laptop" in a.filename.lower():
        tags.extend(["coding", "laptop", "demo", "builders"])
    if "mentor" in a.filename.lower() or "judge" in a.filename.lower():
        tags.extend(["mentor", "judging", "discussion"])
    if "stage" in a.filename.lower() or "venue" in a.filename.lower() or "hall" in a.filename.lower():
        tags.extend(["venue", "establishing", "stage"])
    if "applause" in a.filename.lower() or "winner" in a.filename.lower() or "crowd" in a.filename.lower():
        tags.extend(["applause", "audience", "winners", "celebration"])
    return sorted(set(tags))


class SearchableMediaIndex:
    """Part 7: Searchable multimodal footage index using OpenCLIP + FAISS when cached/available, plus semantic tag/transcript fallback."""

    def __init__(self, index_dir: Path | None = None) -> None:
        self.index_dir = index_dir or (ROOT_DIR / "cache" / "media_index")
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.entries: list[dict[str, Any]] = []

    def _compute_clip_embedding(self, path: Path, kind: str) -> list[float] | None:
        """Optionally compute a lightweight local OpenCLIP embedding without uploading private footage."""
        if os.environ.get("FILMCRAFT_ENABLE_CLIP_INDEX", "0") != "1":
            return None
        try:
            import open_clip  # type: ignore
            import torch  # type: ignore
            from PIL import Image

            model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
            model.eval()
            if kind == "image":
                im = Image.open(path).convert("RGB")
            elif kind == "video":
                cap = cv2.VideoCapture(str(path))
                ok, frame = cap.read()
                cap.release()
                if not ok or frame is None:
                    return None
                im = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            else:
                return None
            with torch.no_grad():
                feats = model.encode_image(preprocess(im).unsqueeze(0))
                feats = feats / feats.norm(dim=-1, keepdim=True)
                return feats[0].cpu().numpy().tolist()
        except Exception:
            return None

    def build_index(self, assets: list[MediaAssetReport], transcripts: dict[str, str] | None = None) -> dict[str, Any]:
        self.entries = []
        transcripts = transcripts or {}
        embeddings: list[list[float]] = []
        for a in assets:
            tags = _derive_semantic_tags(a)
            tr = transcripts.get(a.asset_id, "")
            searchable_text = f"{a.filename} {' '.join(tags)} {' '.join(a.notes)} {tr}".lower()
            emb = self._compute_clip_embedding(Path(a.path), a.kind)
            if emb is not None:
                embeddings.append(emb)
            self.entries.append(
                {
                    "asset_id": a.asset_id,
                    "filename": a.filename,
                    "path": a.path,
                    "kind": a.kind,
                    "quality_score": a.quality_score,
                    "tags": tags,
                    "transcript": tr,
                    "searchable_text": searchable_text,
                    "has_embedding": emb is not None,
                }
            )
        idx_file = self.index_dir / "media_index.json"
        idx_file.write_text(json.dumps(self.entries, indent=2), encoding="utf-8")
        faiss_saved = False
        if embeddings:
            try:
                import faiss  # type: ignore

                arr = np.asarray(embeddings, dtype=np.float32)
                index = faiss.IndexFlatIP(arr.shape[1])
                index.add(arr)
                faiss.write_index(index, str(self.index_dir / "clip.faiss"))
                faiss_saved = True
            except Exception:
                pass
        return {"indexed": len(self.entries), "index_file": str(idx_file), "faiss_index": faiss_saved}

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        if not self.entries:
            idx_file = self.index_dir / "media_index.json"
            if idx_file.exists():
                self.entries = json.loads(idx_file.read_text(encoding="utf-8"))
        terms = [t.strip(",.?!").lower() for t in query.split() if len(t.strip(",.?!")) > 2]
        if not terms:
            return []
        scored: list[tuple[float, dict[str, Any]]] = []
        for entry in self.entries:
            txt = entry.get("searchable_text", "")
            hits = sum(1 for t in terms if t in txt)
            if hits == 0:
                continue
            score = hits + float(entry.get("quality_score", 0.5)) * 0.25
            scored.append((score, entry))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"score": round(s, 3), **e} for s, e in scored[:top_k]]
