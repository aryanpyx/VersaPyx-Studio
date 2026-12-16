# Design System — VersaPyx Studio (Unslop Graphite Standard)

## 1. Visual Philosophy
Built strictly on anti-slop studio ergonomics (`unslop` visual craft):
- Flat, high-contrast **Graphite Dark** (`#0f0f10` canvas, `#19191b` elevated panel, `#222225` subtle border) and **Studio Crisp Light** (`#f5f6f8` canvas, `#ffffff` surface, `#e2e5ea` hairline border) powered cleanly by CSS variables (`[data-theme="dark"]` / `[data-theme="light"]`).
- Zero decorative rainbow blobs, zero multi-hue purple/cyan gradients on chrome, restrained functional semantic accents only:
  - Primary Action / Info Accent: `#3b82f6` (`Studio Blue`)
  - Success / Live Sync / Audio Safe: `#4cc38a` (`Emerald`)
  - Timeline Highlight / Warn: `#e5a93c` (`Amber`)
  - Razor / Destructive / Playhead: `#e5534b` (`Crimson`)
  - Caption / Highlight Token: `#f59e0b`

## 2. Typography Hierarchy
- **UI Sans**: `'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif` (clean optical legibility, tight tracking on uppercase micro-labels `-0.01em` / `11px`).
- **Telemetry / Timestamps / JSON / TC**: `'JetBrains Mono', 'Cascadia Code', Consolas, monospace` with `tabular-nums` so timecodes (`00:02:12`) and LUFS readouts never jitter.
- **Scale**: `10px` badges/timeline rulers -> `11px` labels/micro-controls -> `12.5px` body/controls -> `15px` card titles -> `18px` modal headers.

## 3. Component Tokens & Accessibility
- **Spacing**: Strict `4px` grid (`gap: 4px, 6px, 8px, 12px, 16px`, panel padding `12px`, card radius `10px`, control radius `7px`).
- **Focus & Contrast**: Visible `:focus-visible` `2px solid var(--accent)` ring across all interactive buttons, tabs, inputs, range controls, and timeline tracks; WCAG AA+ contrast in both Dark and Light themes.
- **Dialogs & Interactive Elements**: Modals use `role="dialog"`, `aria-modal="true"`, `aria-labelledby`, and `Escape` dismissal. Non-button clickable timeline clips/markers use `role="button"` + `tabIndex={0}` + Enter/Space activation.
