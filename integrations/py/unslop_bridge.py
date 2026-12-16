"""HeyDamir Unslop UI craft audit, promo design tokens, snapshot capture, and story video bridge.

Adapted from https://github.com/heydamir/unslop (CC BY 4.0, Damir Sokolovsky / @heydamir).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR

UNSLOP_REPO = ROOT_DIR / "integrations" / "repos" / "unslop"
UNSLOP_SKILL_DIR = ROOT_DIR / ".agents" / "skills" / "unslop"
UNSLOP_SCRIPTS_DIR = UNSLOP_REPO / "skills" / "unslop" / "scripts"

PRODUCT_PROMO_PRESETS: set[str] = {
    "product-launch-film",
    "website-explainer",
    "saas-product-demo",
    "corporate-promo",
    "startup-pitch",
    "animated-poster",
}

PRODUCT_PROMO_KEYWORDS: tuple[str, ...] = (
    "product",
    "site",
    "website",
    "saas",
    "landing",
    "promo",
    "web app",
    "webapp",
    "dashboard",
    "app demo",
    "software",
    "startup",
    "ui",
    "unslop",
    "launch",
)

# Design token ramps sourced verbatim from unslop/skills/unslop/references/tokens.md
UNSLOP_RAMPS: dict[str, dict[str, dict[str, str]]] = {
    "dark": {
        "graphite": {
            "deepest": "#0f0f10",
            "background": "#141415",
            "surface": "#19191b",
            "raised": "#232325",
            "hairline": "rgba(237, 237, 237, 0.08)",
            "textPrimary": "#ededed",
            "textSecondary": "#a1a1a6",
            "textMuted": "#85858b",
            "accent": "#e5e5e7",
            "positive": "#4cc38a",
            "negative": "#e5484d",
        },
        "warm": {
            "deepest": "#12110f",
            "background": "#161513",
            "surface": "#1c1a18",
            "raised": "#262421",
            "hairline": "rgba(239, 233, 222, 0.08)",
            "textPrimary": "#efe9de",
            "textSecondary": "#aaa398",
            "textMuted": "#8a847a",
            "accent": "#e07a3f",
            "positive": "#4cc38a",
            "negative": "#e5484d",
        },
        "ink": {
            "deepest": "#07080d",
            "background": "#0b0d14",
            "surface": "#11141c",
            "raised": "#1a1e28",
            "hairline": "rgba(238, 240, 245, 0.08)",
            "textPrimary": "#eef0f5",
            "textSecondary": "#a3a9b8",
            "textMuted": "#7a8296",
            "accent": "#38bdf8",
            "positive": "#4cc38a",
            "negative": "#e5484d",
        },
    },
    "light": {
        "graphite": {
            "deepest": "#f4f4f5",
            "background": "#fafafa",
            "surface": "#ffffff",
            "raised": "#f4f4f5",
            "hairline": "rgba(23, 23, 23, 0.08)",
            "textPrimary": "#171717",
            "textSecondary": "#525252",
            "textMuted": "#737373",
            "accent": "#171717",
            "positive": "#16a34a",
            "negative": "#dc2626",
        },
        "warm": {
            "deepest": "#efe9df",
            "background": "#f7f4ee",
            "surface": "#fdfbf7",
            "raised": "#efe9df",
            "hairline": "rgba(31, 27, 22, 0.08)",
            "textPrimary": "#1f1b16",
            "textSecondary": "#5e554a",
            "textMuted": "#7b7266",
            "accent": "#c2410c",
            "positive": "#16a34a",
            "negative": "#dc2626",
        },
        "ink": {
            "deepest": "#eceff4",
            "background": "#f5f7fa",
            "surface": "#ffffff",
            "raised": "#eceff4",
            "hairline": "rgba(17, 24, 39, 0.08)",
            "textPrimary": "#111827",
            "textSecondary": "#4b5565",
            "textMuted": "#6b7487",
            "accent": "#0284c7",
            "positive": "#16a34a",
            "negative": "#dc2626",
        },
    },
}

_HYPE_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(pat, re.IGNORECASE)
    for pat in (
        r"\bsupercharg\w*\b",
        r"\bseamless(?:ly)?\b",
        r"\bunlock(?:ing|s)?\b",
        r"\bmagic(?:al)?\b",
        r"\brevolutioniz\w*\b",
        r"\bgame[-\s]?changing\b",
        r"\bai[-\s]?powered\b",
        r"\beffortless(?:ly)?\b",
    )
)
_UNVERIFIED_CLAIM_RE = re.compile(r"\b(?:loved by|trusted by)\s+\d[\d,+]*|\b10x faster\b", re.IGNORECASE)
_EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2728\u26A1\u2705\u26A0]")
_PURPLE_SLOP_RE = re.compile(r"(?:#8b5cf6|#7c3aed|#a855f7|#6366f1|rgba\(\s*139,\s*92,\s*246|from-(?:violet|purple|indigo)|to-(?:cyan|pink|fuchsia))", re.IGNORECASE)
_GRADIENT_TEXT_RE = re.compile(r"(?:background-clip\s*:\s*text|-webkit-background-clip\s*:\s*text|bg-clip-text)", re.IGNORECASE)
_GLOW_SHADOW_RE = re.compile(r"(?:box-shadow|drop-shadow)[^;}\n]*(?:0\s+0\s+\d+px|blur\(\d+px\))", re.IGNORECASE)
_HEAVY_WEIGHT_RE = re.compile(r"(?:font-weight\s*:\s*(?:700|800|900)\b|font-(?:bold|extrabold|black)\b)", re.IGNORECASE)
_UPPERCASE_LABEL_RE = re.compile(r"(?:text-transform\s*:\s*uppercase|\buppercase\b[^\"']*\btracking-(?:wide|wider|widest)\b)", re.IGNORECASE)
_MOTION_SLOP_RE = re.compile(r"(?:animate-(?:pulse|ping|bounce)|transition\s*:\s*all\b|transition-all\b|hover:scale)", re.IGNORECASE)
_ARBITRARY_SPACING_RE = re.compile(r"\b(?:p|px|py|pt|pb|pl|pr|m|mt|mb|ml|mr|gap|w|h)-\[(?!0px)(?:\d+)px\]")


def is_product_site_promo(prompt: str = "", preset_id: str | None = None) -> bool:
    """Return True when editing a product promo, SaaS demo, website explainer, or UI video."""
    if preset_id and preset_id in PRODUCT_PROMO_PRESETS:
        return True
    low = (prompt or "").lower()
    return any(kw in low for kw in PRODUCT_PROMO_KEYWORDS)


def find_chrome_executable() -> str | None:
    """Locate a Chromium/Chrome executable usable by Unslop's Playwright scripts on Windows/POSIX."""
    for key in ("CHROME_PATH", "PLAYWRIGHT_CHROME"):
        val = os.environ.get(key, "").strip()
        if val and Path(val).exists():
            return val
    ms_pw = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright" if os.name == "nt" else Path.home() / ".cache" / "ms-playwright"
    if ms_pw.exists():
        for pattern in ("chrome.exe", "chrome-headless-shell.exe", "chrome", "chrome-headless-shell"):
            hits = sorted(ms_pw.rglob(pattern), reverse=True)
            if hits:
                return str(hits[0])
    return None


def probe_unslop() -> dict[str, Any]:
    """Return live availability telemetry for heydamir/unslop inside VersaPyx Studio."""
    snap = UNSLOP_SCRIPTS_DIR / "snapshot.mjs"
    story = UNSLOP_SCRIPTS_DIR / "story.mjs"
    chrome = find_chrome_executable()
    ffmpeg = shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or shutil.which("ffmpeg")
    return {
        "repo_cloned": (UNSLOP_REPO / "LICENSE").exists(),
        "repo_path": str(UNSLOP_REPO),
        "skill_installed": (UNSLOP_SKILL_DIR / "SKILL.md").exists(),
        "snapshot_script": str(snap) if snap.exists() else None,
        "story_script": str(story) if story.exists() else None,
        "playwright_present": (ROOT_DIR / "node_modules" / "playwright").exists(),
        "chrome_executable": chrome,
        "ffmpeg_path": ffmpeg,
        "license": "CC-BY-4.0",
        "attribution": "Damir Sokolovsky (@heydamir)",
    }


def _off_grid_spacing_matches(raw: str) -> list[str]:
    bad: list[str] = []
    for tok in _ARBITRARY_SPACING_RE.findall(raw):
        m = re.search(r"\[(\d+)px\]", tok)
        if m and int(m.group(1)) % 4 != 0:
            bad.append(tok)
    return bad


def audit_ui_html(source: str | Path) -> dict[str, Any]:
    """Audit raw HTML/CSS/TSX string or file against HeyDamir Unslop UI slop criteria."""
    src_label = "inline"
    if isinstance(source, Path) or (isinstance(source, str) and len(source) < 300 and "\n" not in source and Path(source).exists()):
        from engine.security import resolve_safe_workspace_path
        import tempfile
        p = resolve_safe_workspace_path(str(source), allow_dirs=(ROOT_DIR, Path(tempfile.gettempdir())), block_sensitive=True)
        src_label = str(p)
        content = p.read_text(encoding="utf-8", errors="ignore")
    else:
        content = str(source)

    signs: list[dict[str, str]] = []

    def add(category: str, sign: str, fix: str, detail: str = "") -> None:
        signs.append({"category": category, "sign": sign, "fix": fix, "location": f"{src_label}{': ' + detail if detail else ''}"})

    if _PURPLE_SLOP_RE.search(content):
        add("Surfaces & Color", "Purple/violet/indigo-to-cyan gradient or color wash", "Use one tinted neutral ramp and a single restrained brand accent")
    if _GRADIENT_TEXT_RE.search(content):
        add("Surfaces & Color", "Gradient clipped headline or metric text", "Switch to solid primary text color from neutral ramp")
    if _GLOW_SHADOW_RE.search(content):
        add("Surfaces & Color", "Glow shadow or blurred glow layer on chrome", "Depth via surface step + 6-10% hairline border")
    if _EMOJI_RE.search(content):
        add("Icons", "Decorative emojis in chrome, headings, or pills", "Replace with 16-18px 1.5-stroke monochrome line icons or plain numbers")
    if _HEAVY_WEIGHT_RE.search(content):
        add("Type", "Overweight headings (700-900)", "Use weights 400-500 (600 rare emphasis) and scale size for hierarchy")
    if _UPPERCASE_LABEL_RE.search(content):
        add("Type", "Uppercase wide-tracked labels", "Use sentence case with 0 to 0.01em letter spacing")
    if _MOTION_SLOP_RE.search(content):
        add("Motion", "Ambient pulse/bounce, transition:all, or card hover scale", "Transition explicit color/transform/opacity on one ease-out curve")
    if "!" in re.sub(r"<!--.*?-->|!important|!doctype|!\[CDATA", "", content, flags=re.IGNORECASE | re.DOTALL):
        add("Copy", "Exclamation mark in interface copy", "Use calm plain statement without exclamation marks")

    for pat in _HYPE_PATTERNS:
        m = pat.search(content)
        if m:
            add("Copy", f"Hype phrase '{m.group(0)}'", "State concrete product behavior for the user")
    m_claim = _UNVERIFIED_CLAIM_RE.search(content)
    if m_claim:
        add("Copy", f"Unverified social proof/speed claim '{m_claim.group(0)}'", "Replace with verified specific figure or remove")

    off_grid = _off_grid_spacing_matches(content)
    if off_grid:
        add("Spacing", f"Off-4px arbitrary spacing tokens ({', '.join(off_grid[:4])})", "Snap spacing values to 4px grid (4, 8, 12, 16, 20, 24, 32)")

    score = max(0, 100 - len(signs) * 11)
    severity = "none" if not signs else ("light" if len(signs) <= 3 else "heavy")
    return {
        "source": src_label,
        "severity": severity,
        "score_100": score,
        "sign_count": len(signs),
        "signs": signs,
        "attribution": "heydamir/unslop (CC BY 4.0)",
    }


def sanitize_promo_copy(text: str, *, is_short_label: bool = True) -> str:
    """Remove emojis, hype cliches, exclamation marks, and stray trailing periods from promo copy."""
    if not text:
        return ""
    cleaned = _EMOJI_RE.sub("", text)
    cleaned = cleaned.replace("!!", "").replace("!", "")
    for pat in _HYPE_PATTERNS:
        cleaned = pat.sub("", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" -–—·|,")
    if is_short_label and len(cleaned.split()) <= 8:
        cleaned = cleaned.rstrip(".")
    return cleaned


def _looks_like_purple_slop_hex(hex_color: str | None) -> bool:
    if not hex_color:
        return False
    low = hex_color.strip().lower()
    return low in {"#8b5cf6", "#7c3aed", "#a855f7", "#6366f1", "#9333ea", "#c084fc"}


def select_unslop_tokens(
    prompt: str,
    preset_id: str,
    brand_name: str,
    existing_palette: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Build Unslop direction and neutral ramp design tokens for product/site promo videos."""
    low = (prompt or "").lower()
    theme = "light" if any(k in low for k in ("light mode", "light theme", "paper", "editorial white", "clean white")) else "dark"

    if any(k in low for k in ("commerce", "store", "craft", "Studio", "coffee", "warm", "food", "editorial")) or preset_id == "corporate-promo":
        world_ramp = "warm" if "warm" in low or "craft" in low or "store" in low else "graphite"
    elif any(k in low for k in ("dashboard", "console", "analytics", "workspace", "finance", "saas")):
        world_ramp = "graphite"
    else:
        world_ramp = "ink"

    ramp = dict(UNSLOP_RAMPS[theme][world_ramp])
    brand_accent = ramp["accent"]
    if existing_palette:
        cand_accent = existing_palette.get("accent") or existing_palette.get("primary")
        if cand_accent and not _looks_like_purple_slop_hex(cand_accent):
            # Avoid off-ramp neon cyan/purple pair when ramp is warm
            brand_accent = cand_accent

    palette = {
        "primary": ramp["textPrimary"] if theme == "dark" else brand_accent,
        "secondary": ramp["textSecondary"],
        "accent": brand_accent,
        "background": ramp["background"],
        "surface": ramp["surface"],
        "raised": ramp["raised"],
        "hairline": ramp["hairline"],
        "textPrimary": ramp["textPrimary"],
        "textSecondary": ramp["textSecondary"],
        "textMuted": ramp["textMuted"],
        "positive": ramp["positive"],
        "negative": ramp["negative"],
    }

    direction = {
        "product": f"{brand_name or 'Product'} product and site showcase tailored for buyers evaluating real capabilities",
        "character": "exact, calm, product-grounded",
        "world": f"{world_ramp} {theme} interface surfaces with crisp typographic hierarchy",
        "moments": "Live product UI screen capture and measured metric callout",
        "signature": "1px neutral hairline frame with tabular numeric readout",
    }

    typography = {
        "headingFont": "Geist, Inter, system-ui, sans-serif",
        "bodyFont": "Inter, system-ui, sans-serif",
        "monoFont": "JetBrains Mono, Geist Mono, monospace",
        "headingWeight": 500,
        "bodyWeight": 400,
        "trackingEm": -0.025,
        "textCase": "none",
        "captionStyle": "clean-bar-highlight",
        "lowerThirdStyle": "hairline-spec-tag",
        "safeMarginPct": 7,
    }

    return {
        "theme": theme,
        "ramp": world_ramp,
        "palette": palette,
        "typography": typography,
        "direction": direction,
    }


def audit_promo_timeline(timeline_dict: dict[str, Any]) -> dict[str, Any]:
    """Inspect a promo TimelineSpec dictionary against Unslop UI/promo quality rules."""
    warnings: list[str] = []
    palette = timeline_dict.get("palette") or {}
    typo = timeline_dict.get("typography") or {}
    clips = timeline_dict.get("clips") or []

    for key in ("primary", "accent", "background", "surface"):
        if _looks_like_purple_slop_hex(palette.get(key)):
            warnings.append(f"Palette.{key} uses default violet/indigo slop hex '{palette.get(key)}'")

    if str(typo.get("textCase", "none")).lower() == "uppercase":
        warnings.append("Typography enforces uppercase labels instead of Unslop sentence case")
    hw = typo.get("headingWeight")
    if isinstance(hw, (int, float)) and hw >= 700:
        warnings.append(f"Typography headingWeight={hw} exceeds Unslop 400-600 ceiling")

    for clip in clips:
        cid = clip.get("clip_id", "clip")
        ov = clip.get("motion_overlay") or {}
        if ov.get("easing") == "overshootPunch":
            warnings.append(f"{cid} uses bouncy overshootPunch on a UI/product promo")
        for field in ("title", "subtitle", "lowerThirdTitle", "lowerThirdSubtitle"):
            val = str(ov.get(field) or "")
            if not val:
                continue
            if "!" in val or _EMOJI_RE.search(val):
                warnings.append(f"{cid} {field} contains exclamation mark or emoji slop: '{val}'")
            if any(p.search(val) for p in _HYPE_PATTERNS):
                warnings.append(f"{cid} {field} uses generic hype copy: '{val}'")
        vfx = clip.get("vfx") or {}
        if float(vfx.get("bloom") or 0) > 0.28 and ov.get("uiCraft"):
            warnings.append(f"{cid} has excessive bloom ({vfx.get('bloom')}) over UI surface")

    return {
        "passed": len(warnings) == 0,
        "checked_clips": len(clips),
        "warnings": warnings,
    }


def _playwright_node_env() -> dict[str, str]:
    env = dict(os.environ)
    chrome = find_chrome_executable()
    if chrome and not env.get("CHROME_PATH"):
        env["CHROME_PATH"] = chrome
    ff = shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or shutil.which("ffmpeg")
    if ff:
        ff_dir = str(Path(ff).resolve().parent)
        env["PATH"] = f"{ff_dir}{os.pathsep}{env.get('PATH', '')}"
    return env


def capture_site_snapshot(
    target_url_or_file: str,
    out_html: str | Path,
    *,
    dark: bool | None = True,
    width: int = 1440,
    height: int = 810,
    label: str = "original",
    timeout: float = 90.0,
) -> dict[str, Any]:
    """Snapshot a live URL or local HTML UI using Unslop's `snapshot.mjs` + run slop audit."""
    from engine.security import resolve_safe_workspace_path, validate_http_url
    import tempfile
    raw_target = str(target_url_or_file).strip()
    if "://" in raw_target:
        target_url_or_file = validate_http_url(raw_target, allow_localhost=True)
    else:
        target_url_or_file = str(resolve_safe_workspace_path(raw_target, allow_dirs=(ROOT_DIR, Path(tempfile.gettempdir())), block_sensitive=True))

    snap = UNSLOP_SCRIPTS_DIR / "snapshot.mjs"
    if not snap.exists():
        raise FileNotFoundError(f"Unslop snapshot.mjs not found at {snap}")
    out_p = Path(out_html).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["node", str(snap), str(target_url_or_file), str(out_p), label, "--width", str(width), "--height", str(height)]
    if dark is True:
        cmd.append("--dark")
    elif dark is False:
        cmd.append("--light")

    res = subprocess.run(
        cmd,
        cwd=str(ROOT_DIR),
        env=_playwright_node_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )
    if res.returncode != 0 or not out_p.exists():
        raise RuntimeError(f"Unslop snapshot.mjs failed (rc={res.returncode}): {res.stderr.strip() or res.stdout.strip()}")

    live_png = out_p.with_suffix(".live.png")
    audit = audit_ui_html(out_p)
    return {
        "html_path": str(out_p),
        "live_png_path": str(live_png) if live_png.exists() else None,
        "audit": audit,
        "log": res.stdout.strip(),
    }


def build_unslop_story_html(
    brand_name: str,
    headline: str,
    subhead: str,
    out_story_html: str | Path,
    *,
    cta_label: str = "Start free",
    bad_headline: str | None = None,
    metric_label: str = "Active workflows",
    metric_value: str = "4,820",
) -> Path:
    """Create a multi-pass `story.html` for rendering a before->after Unslop product promo video."""
    import html as _html
    out_p = Path(out_story_html).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    clean_brand = _html.escape(sanitize_promo_copy(brand_name) or "Product", quote=True)
    clean_head = _html.escape(sanitize_promo_copy(headline), quote=True)
    clean_sub = _html.escape(sanitize_promo_copy(subhead, is_short_label=False), quote=True)
    clean_cta = _html.escape(sanitize_promo_copy(cta_label) or "Get started", quote=True)
    slop_head = _html.escape(bad_headline or f"Supercharge {sanitize_promo_copy(brand_name) or 'Product'} with AI Magic!!", quote=True)
    metric_label = _html.escape(str(metric_label), quote=True)
    metric_value = _html.escape(str(metric_value), quote=True)

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="unslop-steps" content="Spacing, Color, Copy and Type, Details">
<meta name="unslop-frame" content="0 0 960">
<title>{clean_brand} — Unslop Story</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: Inter, system-ui, sans-serif; background: #100924; color: #f5f3ff; }}
  .canvas {{ width: 960px; padding: 31px; min-height: 900px; }}
  .shell {{
    background: linear-gradient(135deg, rgba(139,92,246,0.22), rgba(6,182,212,0.14));
    border: 2px solid #8b5cf6;
    border-radius: 26px;
    padding: 19px;
    box-shadow: 0 0 28px rgba(139,92,246,0.42);
  }}
  .top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 13px; }}
  .brand {{ font-size: 18px; font-weight: 900; }}
  .badge {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.16em; padding: 6px 14px; border-radius: 20px; background: rgba(168,85,247,0.35); border: 1px solid #c084fc; }}
  .hero h1 {{ font-size: 44px; font-weight: 900; line-height: 1.08; margin: 13px 0 9px; letter-spacing: -0.04em; }}
  .hero p {{ font-size: 17px; color: #c4b5fd; margin: 0 0 17px; max-width: 540px; }}
  .cta {{ display: inline-block; padding: 12px 22px; border-radius: 24px; background: linear-gradient(90deg, #8b5cf6, #06b6d4); color: #fff; font-weight: 700; font-size: 14px; text-decoration: none; }}
  .card {{ margin-top: 19px; background: rgba(30,27,75,0.75); border: 1px solid rgba(167,139,250,0.4); border-radius: 22px; padding: 15px; }}
  .k-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.14em; color: #c4b5fd; }}
  .k-val {{ font-size: 32px; font-weight: 800; margin-top: 6px; }}

  /* Step 1: 4px rhythm */
  html.s1 .canvas {{ padding: 48px; }}
  html.s1 .shell {{ padding: 32px; }}
  html.s1 .top {{ margin-bottom: 32px; }}
  html.s1 .hero h1 {{ margin: 0 0 16px; }}
  html.s1 .hero p {{ margin: 0 0 24px; }}
  html.s1 .card {{ margin-top: 28px; padding: 24px; }}

  /* Step 2: Quiet ink neutral ramp + hairline */
  html.s2 body {{ background: #0b0d14; color: #eef0f5; }}
  html.s2 .shell {{ background: #11141c; border-color: rgba(238,240,245,0.10); border-width: 1px; box-shadow: none; }}
  html.s2 .hero p {{ color: #a3a9b8; }}
  html.s2 .cta {{ background: #eef0f5; color: #0b0d14; }}
  html.s2 .card {{ background: #1a1e28; border-color: rgba(238,240,245,0.08); }}
  html.s2 .k-label {{ color: #7a8296; }}

  /* Step 3: Calm product copy & crisp weights */
  html.s3 .brand {{ font-weight: 500; letter-spacing: -0.01em; }}
  html.s3 .hero h1 {{ font-weight: 500; letter-spacing: -0.025em; }}
  html.s3 .k-label {{ text-transform: none; letter-spacing: 0.01em; font-size: 12px; }}
  html.s3 .k-val {{ font-weight: 500; font-variant-numeric: tabular-nums; }}

  /* Step 4: Nested radii & measured details */
  html.s4 .shell {{ border-radius: 16px; }}
  html.s4 .card {{ border-radius: 12px; }}
  html.s4 .cta {{ border-radius: 8px; font-weight: 500; }}
</style>
</head>
<body>
  <main class="canvas">
    <section class="shell" data-radius>
      <div class="top" data-gap="main">
        <div class="brand"><span class="swap" data-at="3"><span class="from">✨ {clean_brand} AI</span><span class="to">{clean_brand}</span></span></div>
        <span class="badge" data-out="2">New ✨ 2.0</span>
      </div>
      <div class="hero" data-gap="main">
        <h1 data-slop="Hype & heavy weight"><span class="swap" data-at="3"><span class="from">{slop_head}</span><span class="to">{clean_head}</span></span></h1>
        <p data-gap="main">{clean_sub}</p>
        <a class="cta" href="#start" data-radius>{clean_cta}</a>
      </div>
      <div class="card" data-gap="main" data-radius data-slop="Violet card & glow">
        <div class="k-label">{metric_label}</div>
        <div class="k-val">{metric_value}</div>
      </div>
    </section>
  </main>
</body>
</html>
"""
    out_p.write_text(html, encoding="utf-8")
    return out_p


def render_unslop_story_video(
    story_html: str | Path,
    out_mp4: str | Path,
    *,
    wide: bool = False,
    timeout: float = 240.0,
) -> dict[str, Any]:
    """Render an animated Unslop step-by-step UI promo story video via Playwright + FFmpeg."""
    story_script = UNSLOP_SCRIPTS_DIR / "story.mjs"
    if not story_script.exists():
        raise FileNotFoundError(f"Unslop story.mjs not found at {story_script}")
    in_p = Path(story_html).resolve()
    out_p = Path(out_mp4).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["node", str(story_script), str(in_p), str(out_p)]
    if wide:
        cmd.append("--wide")
    res = subprocess.run(
        cmd,
        cwd=str(ROOT_DIR),
        env=_playwright_node_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )
    if res.returncode != 0 or not out_p.exists():
        raise RuntimeError(f"Unslop story.mjs failed (rc={res.returncode}): {res.stderr.strip() or res.stdout.strip()}")
    return {
        "story_html": str(in_p),
        "output_mp4": str(out_p),
        "wide": wide,
        "credit": "unslop by @heydamir",
        "license": "CC-BY-4.0",
        "log": res.stdout.strip(),
    }
