"""Hardware & rendering throughput benchmark utility (Part 12)."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from engine.hardware import ROOT_DIR, detect_hardware


def run_encode_benchmark() -> dict:
    hw = detect_hardware()
    out_dir = ROOT_DIR / "benchmarks" / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {"hardware": hw.to_dict(), "benchmarks": []}
    encoders = ["libx264"]
    if hw.nvenc_h264:
        encoders.append("h264_nvenc")
    for enc in encoders:
        out_mp4 = out_dir / f"bench_{enc}.mp4"
        t0 = time.perf_counter()
        subprocess.run(
            [
                hw.ffmpeg_path or "ffmpeg",
                "-y",
                "-f", "lavfi", "-t", "5", "-i", "testsrc2=size=1920x1080:rate=30",
                "-c:v", enc,
                "-pix_fmt", "yuv420p",
                str(out_mp4),
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )
        dt = round(time.perf_counter() - t0, 3)
        results["benchmarks"].append({"encoder": enc, "frames": 150, "elapsed_sec": dt, "fps_achieved": round(150.0 / max(0.01, dt), 1)})
    (ROOT_DIR / "benchmarks" / "last_benchmark.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    print(json.dumps(run_encode_benchmark(), indent=2))
