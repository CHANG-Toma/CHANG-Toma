#!/usr/bin/env python3
"""Generate cozy header (spinning CodeByToma logo) + BotByToma bento row."""

from __future__ import annotations

import base64
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
LOGO_PNG = ROOT / "img" / "CodeByToma.png"

FONT_SANS = (
    '"Inter Tight", -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif'
)
FONT_MONO = (
    '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'
)

THEMES = {
    "light": {
        "bg": "#F3E9D8",
        "panel": "#FAF3E8",
        "soft": "#E2D2B8",
        "line": "#8B6914",
        "text": "#3D2E24",
        "muted": "#7A6552",
        "accent": "#A67C52",
        "wash": "#C4A574",
    },
    "dark": {
        "bg": "#2A2118",
        "panel": "#3A2E22",
        "soft": "#4F3F2E",
        "line": "#C4A574",
        "text": "#F3E9D8",
        "muted": "#B8A088",
        "accent": "#D4B896",
        "wash": "#A67C52",
    },
}

CAT_OPEN = [
    "..OO......OO..",
    ".OOOO....OOOO.",
    ".OOBOOOOOOBOO.",
    ".OOOOOOOOOOOO.",
    ".OOKKOOOOOKKO.",
    ".OOKWOOOOOKWO.",
    ".OOOOOPPPPOOO.",
    "..OOWWWWWWO...",
    "...AAAAAAAA...",
    "..OOOOOOOOOO..",
    "..OO..OO..OO..",
    "..............",
]
CAT_CLOSED = [
    "..............",
    "..OO......OO..",
    ".OOOO....OOOO.",
    ".OOBOOOOOOBOO.",
    ".OOOOOOOOOOOO.",
    ".OOKKOOOOOKKO.",
    ".OOOOOPPPPOOO.",
    "..OOWWWWWWO...",
    "...AAAAAAAA...",
    "..OOOOOOOOOO..",
    "..OO..OO..OO..",
    "..............",
]
PIXEL_MUG = [
    "............",
    ".CCCCCCCC...",
    ".CBBBBBBC...",
    ".CWWWWWWCCC.",
    ".CWWAAWWC.C.",
    ".CWWAAWWC.C.",
    ".CWWWWWWCCC.",
    ".CWWWWWWC...",
    "..CCCCCC....",
    "............",
]


def grid_to_paths(rows: list[str], palette: dict[str, str], ox: float, oy: float, px: float) -> str:
    parts: list[str] = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "." or ch not in palette:
                continue
            parts.append(
                f'<rect x="{ox + x * px:.1f}" y="{oy + y * px:.1f}" width="{px:.1f}" '
                f'height="{px:.1f}" fill="{palette[ch]}" shape-rendering="crispEdges"/>'
            )
    return "\n".join(parts)


def logo_data_uri() -> str:
    return "data:image/png;base64," + base64.b64encode(LOGO_PNG.read_bytes()).decode("ascii")


def build_header(mode: str, data_uri: str) -> str:
    t = THEMES[mode]
    uid = f"hdr-{mode}"
    # Real CodeByToma.png embedded + CSS spin (works when SVG is loaded as <img>)
    # Zoom logo ~18% inside the circular clip
    logo_size = 156
    logo_off = -(logo_size / 2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="846" height="180" viewBox="0 0 846 180" role="img" aria-label="Toma Chang CodeByToma">
  <title>Toma Chang CodeByToma</title>
  <defs>
    <linearGradient id="g-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg"]}"/>
      <stop offset="55%" stop-color="{t["panel"]}"/>
      <stop offset="100%" stop-color="{t["soft"]}"/>
    </linearGradient>
    <clipPath id="clip-{uid}"><circle cx="0" cy="0" r="66"/></clipPath>
  </defs>
  <style>
    @keyframes fadeIn_{uid} {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes spinLogo_{uid} {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .fade-{uid} {{ animation: fadeIn_{uid} 1.1s ease-out both; }}
    .logo-spin-{uid} {{
      transform-origin: 0px 0px;
      animation: spinLogo_{uid} 16s linear infinite;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .fade-{uid}, .logo-spin-{uid} {{ animation: none !important; }}
    }}
  </style>

  <rect width="846" height="180" fill="url(#g-{uid})"/>
  <rect x="1" y="1" width="844" height="178" fill="none" stroke="{t["soft"]}" stroke-width="1.2"/>

  <g class="fade-{uid}">
    <text x="36" y="82" font-family='{FONT_SANS}' font-size="42" font-weight="800" fill="{t["text"]}">Toma Chang</text>
    <text x="36" y="116" font-family='{FONT_MONO}' font-size="15" fill="{t["accent"]}">Full-Stack · CodeByToma</text>
    <text x="36" y="142" font-family='{FONT_SANS}' font-size="13" fill="{t["muted"]}">M2 Lead · ENSITECH · Syngenta</text>
  </g>

  <g transform="translate(740 90)">
    <circle cx="0" cy="0" r="70" fill="{t["panel"]}" stroke="{t["wash"]}" stroke-width="2"/>
    <g class="logo-spin-{uid}" clip-path="url(#clip-{uid})">
      <image href="{data_uri}" xlink:href="{data_uri}" x="{logo_off}" y="{logo_off}" width="{logo_size}" height="{logo_size}"/>
    </g>
  </g>
</svg>
"""


def build_bento(mode: str) -> str:
    """BotByToma companion (632) + coffee (204) = 846."""
    t = THEMES[mode]
    # reuse CAD-ish soft borders but cozy palette
    uid = f"bento-{mode}"
    gap = 10
    w_pet, w_tile = 632, 204
    h = 160
    x0, x1 = 0, w_pet + gap

    pal = {
        "O": "#F59E0B",
        "B": "#FDE68A",
        "K": "#111214",
        "W": "#FFFFFF",
        "P": "#FB7185",
        "A": t["accent"],
    }
    # 14×12 sprite @ 5px = 70×60 — center inside 90×90 frame at (18,42)
    box_x, box_y, box = 18, 42, 90
    px = 5
    spr_w, spr_h = 14 * px, 12 * px
    ox = box_x + (box - spr_w) / 2
    oy = box_y + (box - spr_h) / 2
    open_g = grid_to_paths(CAT_OPEN, pal, ox, oy, px)
    closed_g = grid_to_paths(CAT_CLOSED, pal, ox, oy, px)

    msg1 = "Creating end-to-end apps"
    msg2 = "&amp; AI system design."

    cx = x1 + 102
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="160" viewBox="0 0 846 160" role="img" aria-label="BotByToma companion and AI system design">
  <title>BotByToma · Desk companion</title>
  <style>
    @keyframes petA_{uid} {{ 0%, 78%, 100% {{ opacity: 1; }} 79%, 99% {{ opacity: 0; }} }}
    @keyframes petB_{uid} {{ 0%, 78%, 100% {{ opacity: 0; }} 79%, 99% {{ opacity: 1; }} }}
    @keyframes led_{uid} {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes pulse_{uid} {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes flow_{uid} {{ 0% {{ stroke-dashoffset: 40; }} 100% {{ stroke-dashoffset: 0; }} }}
    .pet-a-{uid} {{ animation: petA_{uid} 3.6s steps(1, end) infinite; }}
    .pet-b-{uid} {{ opacity: 0; animation: petB_{uid} 3.6s steps(1, end) infinite; }}
    .pet-led-{uid} {{ animation: led_{uid} 2.4s ease-in-out infinite; }}
    .n1-{uid}, .n2-{uid}, .n3-{uid} {{ animation: pulse_{uid} 2.2s ease-in-out infinite; }}
    .n2-{uid} {{ animation-delay: 0.4s; }}
    .n3-{uid} {{ animation-delay: 0.8s; }}
    .flow-{uid} {{ stroke-dasharray: 6 6; animation: flow_{uid} 1.6s linear infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .pet-a-{uid}, .pet-b-{uid}, .pet-led-{uid}, .n1-{uid}, .n2-{uid}, .n3-{uid}, .flow-{uid} {{ animation: none !important; }}
      .pet-a-{uid} {{ opacity: 1 !important; }}
      .pet-b-{uid} {{ opacity: 0 !important; }}
    }}
  </style>

  <rect width="846" height="160" fill="{t["bg"]}"/>

  <!-- BotByToma -->
  <rect x="0.5" y="0.5" width="{w_pet - 1}" height="159" fill="{t["panel"]}" stroke="{t["soft"]}" stroke-width="1.2" rx="10"/>
  <text x="16" y="22" font-family='{FONT_MONO}' font-size="10" font-weight="700" fill="{t["accent"]}">COMPANION</text>
  <text x="{w_pet - 16}" y="22" text-anchor="end" font-family='{FONT_MONO}' font-size="10" fill="{t["muted"]}">BOT · CODING</text>
  <line x1="14" y1="30" x2="{w_pet - 14}" y2="30" stroke="{t["soft"]}" stroke-width="1"/>

  <rect x="{box_x}" y="{box_y}" width="{box}" height="{box}" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1" rx="8"/>
  <g class="pet-a-{uid}">{open_g}</g>
  <g class="pet-b-{uid}">{closed_g}</g>

  <text x="128" y="58" font-family='{FONT_SANS}' font-size="20" font-weight="700" fill="{t["text"]}">BotByToma</text>
  <rect x="500" y="42" width="110" height="20" fill="{t["bg"]}" stroke="{t["soft"]}" stroke-width="1" rx="4"/>
  <rect class="pet-led-{uid}" x="508" y="49" width="5" height="5" fill="{t["accent"]}" shape-rendering="crispEdges"/>
  <text x="518" y="56" font-family='{FONT_MONO}' font-size="10" font-weight="700" fill="{t["text"]}">CODING</text>

  <rect x="128" y="70" width="360" height="48" fill="{t["bg"]}" stroke="{t["soft"]}" stroke-width="1" rx="6"/>
  <text x="142" y="90" font-family='{FONT_SANS}' font-size="13" fill="{t["muted"]}">{msg1}</text>
  <text x="142" y="108" font-family='{FONT_SANS}' font-size="13" fill="{t["muted"]}">{msg2}</text>
  <text x="128" y="140" font-family='{FONT_MONO}' font-size="11" fill="{t["muted"]}">LV.08 · DESK COMPANION</text>

  <!-- AI / System Design focus (replaces coffee) -->
  <rect x="{x1 + 0.5}" y="0.5" width="{w_tile - 1}" height="159" fill="{t["panel"]}" stroke="{t["soft"]}" stroke-width="1.2" rx="10"/>
  <text x="{x1 + 14}" y="22" font-family='{FONT_MONO}' font-size="10" font-weight="700" fill="{t["accent"]}">FOCUS</text>
  <text x="{x1 + w_tile - 14}" y="22" text-anchor="end" font-family='{FONT_MONO}' font-size="10" fill="{t["muted"]}">AI</text>
  <line x1="{x1 + 12}" y1="30" x2="{x1 + w_tile - 12}" y2="30" stroke="{t["soft"]}" stroke-width="1"/>
  <rect x="{x1 + 14}" y="40" width="176" height="70" fill="{t["bg"]}" stroke="{t["soft"]}" stroke-width="1" rx="6"/>
  <line class="flow-{uid}" x1="{cx - 40}" y1="62" x2="{cx + 40}" y2="62" stroke="{t["accent"]}" stroke-width="1.6"/>
  <line class="flow-{uid}" x1="{cx}" y1="62" x2="{cx - 28}" y2="92" stroke="{t["accent"]}" stroke-width="1.4"/>
  <line class="flow-{uid}" x1="{cx}" y1="62" x2="{cx + 28}" y2="92" stroke="{t["accent"]}" stroke-width="1.4"/>
  <circle class="n1-{uid}" cx="{cx - 40}" cy="62" r="7" fill="{t["panel"]}" stroke="{t["accent"]}" stroke-width="1.6"/>
  <circle class="n2-{uid}" cx="{cx + 40}" cy="62" r="7" fill="{t["panel"]}" stroke="{t["accent"]}" stroke-width="1.6"/>
  <circle class="n3-{uid}" cx="{cx}" cy="62" r="8" fill="{t["accent"]}" fill-opacity="0.25" stroke="{t["accent"]}" stroke-width="1.8"/>
  <circle cx="{cx - 28}" cy="92" r="6" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.3"/>
  <circle cx="{cx + 28}" cy="92" r="6" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.3"/>
  <text x="{cx}" y="132" text-anchor="middle" font-family='{FONT_SANS}' font-size="13" font-weight="700" fill="{t["text"]}">AI Systems</text>
  <text x="{cx}" y="148" text-anchor="middle" font-family='{FONT_MONO}' font-size="10" fill="{t["muted"]}">E2E · DESIGN</text>
</svg>
"""


def validate(content: str, path: Path) -> None:
    ET.fromstring(content)
    if "<script" in content.lower():
        raise ValueError(f"script in {path}")
    if "@keyframes" in content and "prefers-reduced-motion" not in content:
        raise ValueError(f"missing reduced-motion in {path}")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    if not LOGO_PNG.exists():
        raise SystemExit(f"Missing logo: {LOGO_PNG}")
    data_uri = logo_data_uri()
    files = {}
    for mode in ("light", "dark"):
        files[f"header-profile-{mode}.svg"] = build_header(mode, data_uri)
        files[f"bento-botbytoma-{mode}.svg"] = build_bento(mode)

    for name, content in files.items():
        path = ASSETS / name
        # allow data: image embeds of the local logo
        ET.fromstring(content)
        if "<script" in content.lower():
            raise ValueError(f"script in {path}")
        if "@keyframes" in content and "prefers-reduced-motion" not in content:
            raise ValueError(f"missing reduced-motion in {path}")
        path.write_text(content, encoding="utf-8", newline="\n")
        print("wrote", path.name, f"({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

