"""Manim integration for animated diagrams, metrics, and mathematical callouts."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

MANIM_TEMPLATE = '''
from manim import *
import json, os

CFG = json.loads(os.environ.get("FILMCRAFT_MANIM_CFG", "{}"))

class FilmCraftInfoCard(Scene):
    def construct(self):
        self.camera.background_color = CFG.get("bg", "#090D16")
        title_str = CFG.get("title", "FILMCRAFT")
        subtitle_str = CFG.get("subtitle", "Autonomous Motion Engine")
        accent = CFG.get("accent", "#38BDF8")
        vals = CFG.get("bars", [0.45, 0.72, 0.95])

        title = Text(title_str, font_size=48, weight=BOLD, color=WHITE).to_edge(UP, buff=0.9)
        sub = Text(subtitle_str, font_size=26, color=accent).next_to(title, DOWN, buff=0.25)

        bars = VGroup()
        for idx, val in enumerate(vals[:5]):
            bar = RoundedRectangle(corner_radius=0.1, width=1.1, height=max(0.4, float(val) * 3.2))
            bar.set_fill(accent, opacity=0.85)
            bar.set_stroke(WHITE, width=1.5, opacity=0.4)
            bars.add(bar)
        bars.arrange(RIGHT, buff=0.45, aligned_edge=DOWN).shift(DOWN * 0.6)

        self.play(Write(title, run_time=0.6), FadeIn(sub, shift=UP * 0.2, run_time=0.6))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15, run_time=1.0))
        self.wait(0.8)
        self.play(FadeOut(VGroup(title, sub, bars), run_time=0.4))
'''


def render_manim_card(
    title: str,
    subtitle: str,
    out_dir: str | Path,
    accent: str = "#38BDF8",
    bg: str = "#090D16",
    bars: list[float] | None = None,
    quality: str = "ql",
) -> Path:
    """Render a Manim infographic scene to MP4 using the project Python environment."""
    import os

    out_d = Path(out_dir)
    out_d.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tf:
        tf.write(MANIM_TEMPLATE)
        script_path = Path(tf.name)

    env = os.environ.copy()
    env["FILMCRAFT_MANIM_CFG"] = json.dumps(
        {
            "title": title,
            "subtitle": subtitle,
            "accent": accent,
            "bg": bg,
            "bars": bars or [0.42, 0.74, 0.94],
        }
    )
    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "manim",
                f"-{quality}",
                "--media_dir",
                str(out_d),
                "-o",
                "manim_card.mp4",
                str(script_path),
                "FilmCraftInfoCard",
            ],
            check=True,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
    finally:
        script_path.unlink(missing_ok=True)

    mp4s = list(out_d.rglob("manim_card.mp4"))
    if not mp4s:
        raise FileNotFoundError("Manim did not produce manim_card.mp4")
    return mp4s[0]
