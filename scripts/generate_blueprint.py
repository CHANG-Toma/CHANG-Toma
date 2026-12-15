#!/usr/bin/env python3
"""Generate Architectural Blueprint CAD SVG suite for @CHANG-Toma."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

FONT_SANS = (
    '"Inter Tight", -apple-system, BlinkMacSystemFont, "Segoe UI", '
    '"Noto Sans CJK SC", Arial, sans-serif'
)
FONT_MONO = (
    '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'
)

# Near-white accent override — contrast-safe application per mode
ACCENT_OVERRIDE = "#f9fafb"

THEMES = {
    "light": {
        "bg": "#F4F7FB",
        "panel": "#FFFFFF",
        "grid_minor": "#E3ECF6",
        "grid_major": "#C6D8ED",
        "line": "#0E2A4D",
        "line_soft": "#94B3D8",
        "text": "#0C2340",
        "text_sub": "#2C4C74",
        "text_muted": "#567499",
        # Drawing accent on vellum must stay dark for >=4.5:1
        "accent": "#0E2A4D",
        "cyan": "#1F2937",
        "teal": "#0F766E",
        "amber": "#B45309",
        "tag_bg": "#0E2A4D",
        "tag_fg": ACCENT_OVERRIDE,
        "btn_pri_bg": "#0E2A4D",
        "btn_pri_fg": ACCENT_OVERRIDE,
        "btn_sec_bg": "#FFFFFF",
        "schematic_bg": "#EDF3FA",
        "surface": "#FFFFFF",
        "pattern_bg": "#EDF3FA",
        "highlight": "#B45309",
        "secondary": "#374151",
        "tertiary": "#0F766E",
        "accent_wash": ACCENT_OVERRIDE,
    },
    "dark": {
        "bg": "#0A1E38",
        "panel": "#0D2442",
        "grid_minor": "#112D52",
        "grid_major": "#1B4272",
        "line": "#5EA8F0",
        "line_soft": "#28558A",
        "text": "#ECF5FF",
        "text_sub": "#B3D4F7",
        "text_muted": "#72A2D4",
        "accent": ACCENT_OVERRIDE,
        "cyan": ACCENT_OVERRIDE,
        "teal": "#2DD4BF",
        "amber": "#FBBF24",
        "tag_bg": ACCENT_OVERRIDE,
        "tag_fg": "#07162A",
        "btn_pri_bg": ACCENT_OVERRIDE,
        "btn_pri_fg": "#07162A",
        "btn_sec_bg": "#0D2442",
        "schematic_bg": "#07162B",
        "surface": "#0D2442",
        "pattern_bg": "#07162B",
        "highlight": "#FBBF24",
        "secondary": "#94A3B8",
        "tertiary": "#2DD4BF",
        "accent_wash": ACCENT_OVERRIDE,
    },
}

# --- Profile facts (verified via gh api / URL HEAD checks) ---
PROFILE = {
    "login": "CHANG-Toma",
    "display": "TOMA",
    "display_shadow": "TOMA",
    "dwg_no": "GH-CHANG-TOMA-01",
    "role": "M2 Lead Developer Full-Stack · Project Lead · ENSITECH SQY",
    "stack": "TypeScript · React · Next.js · Symfony · Docker · PostgreSQL",
    "note": "NOTE 01: Alternance Syngenta · ENSITECH M2 · Freelance CodeByToma",
    "site_label": "codebytoma.dev",
    "site_url": "https://www.codebytoma.dev/portfolio",
    "handle": "@CHANG-Toma",
    "author_block": "@CHANG-Toma",
    "flagships": "02",
    "public_repos": "23",
    "ecosystem_label": "ECOSYSTEM",
    "ecosystem_value": "CodeByToma",
    "ecosystem_sub": "· Syngenta",
}

CAT_SPRITE_OPEN = [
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
CAT_SPRITE_CLOSED = [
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

DEMO_LEAK_PATTERNS = [
    r"Furina-he",
    r"NeverGiveUp",
    r"cloudlink",
    r"openpet",
    r"myfurina",
    r"(?<!gitskins\.)blessc\.com",
]


def escape_xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def grid_defs(uid: str, minor: str, major: str) -> str:
    return f"""  <defs>
    <pattern id="gmin-{uid}" width="12" height="12" patternUnits="userSpaceOnUse">
      <path d="M 12 0 L 0 0 0 12" fill="none" stroke="{minor}" stroke-width="0.6"/>
    </pattern>
    <pattern id="gmaj-{uid}" width="48" height="48" patternUnits="userSpaceOnUse">
      <rect width="48" height="48" fill="url(#gmin-{uid})"/>
      <path d="M 48 0 L 0 0 0 48" fill="none" stroke="{major}" stroke-width="0.9"/>
    </pattern>
  </defs>"""


def crosshair(cx: int, cy: int, color: str, r: int = 4) -> str:
    return (
        f'<g stroke="{color}" stroke-width="0.9" fill="none">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'
        f'<line x1="{cx - r - 3}" y1="{cy}" x2="{cx + r + 3}" y2="{cy}"/>'
        f'<line x1="{cx}" y1="{cy - r - 3}" x2="{cx}" y2="{cy + r + 3}"/>'
        f"</g>"
    )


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


def build_hero(mode: str) -> str:
    t = THEMES[mode]
    p = PROFILE
    uid = f"hero-{mode}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="300" viewBox="0 0 846 300" role="img" aria-label="CHANG-Toma — Architectural Blueprint CAD Profile">
  <title>CHANG-Toma — Architectural Blueprint CAD Profile</title>
{grid_defs(uid, t["grid_minor"], t["grid_major"])}
  <style>
    @keyframes cadSweep {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .cad-orbit {{
      transform-origin: 706px 136px;
      animation: cadSweep 24s linear infinite;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .cad-orbit {{ animation: none !important; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="845" height="299" fill="{t["bg"]}"/>
  <rect x="1" y="1" width="844" height="298" fill="url(#gmaj-{uid})"/>
  <rect x="0.5" y="0.5" width="845" height="299" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
  <rect x="10.5" y="10.5" width="825" height="279" fill="none" stroke="{t["line_soft"]}" stroke-width="0.9"/>

  <line x1="10.5" y1="36.5" x2="835.5" y2="36.5" stroke="{t["line"]}" stroke-width="1"/>
  <text x="36" y="27" font-family='{FONT_MONO}' font-size="10.5" font-weight="700" fill="{t["accent"]}">DWG NO. {p["dwg_no"]}</text>
  <text x="230" y="27" font-family='{FONT_MONO}' font-size="10" fill="{t["text_muted"]}">REV 2026.03  ·  SCALE 1:1  ·  PROJ: FULLSTACK</text>
  <rect x="678" y="19.5" width="6" height="6" fill="{t["teal"]}"/>
  <text x="690" y="26.5" font-family='{FONT_MONO}' font-size="10" font-weight="600" fill="{t["text"]}">{p["site_label"]}</text>

  <text x="150" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">A</text>
  <text x="360" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">B</text>
  <text x="570" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">C</text>
  <text x="740" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">D</text>

  <line x1="576.5" y1="36.5" x2="576.5" y2="232.5" stroke="{t["line_soft"]}" stroke-width="1" stroke-dasharray="4 3"/>
  <line x1="10.5" y1="232.5" x2="835.5" y2="232.5" stroke="{t["line"]}" stroke-width="1"/>

  <text x="28" y="61" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{t["accent"]}">SPECIFICATION // DEVELOPER IDENTITY</text>

  <g stroke="{t["line_soft"]}" stroke-width="0.8">
    <line x1="28" y1="73" x2="28" y2="85"/>
    <line x1="248" y1="73" x2="248" y2="85"/>
    <line x1="28" y1="78" x2="108" y2="78"/>
    <line x1="168" y1="78" x2="248" y2="78"/>
    <polygon points="28,78 34,75.5 34,80.5" fill="{t["line_soft"]}"/>
    <polygon points="248,78 242,75.5 242,80.5" fill="{t["line_soft"]}"/>
  </g>
  <text x="138" y="81.5" text-anchor="middle" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">220.0 mm</text>

  <text x="30" y="136" font-family='{FONT_SANS}' font-size="56" font-weight="800" letter-spacing="4" fill="none" stroke="{t["line_soft"]}" stroke-width="0.9">{p["display_shadow"]}</text>
  <text x="27" y="133" font-family='{FONT_SANS}' font-size="56" font-weight="800" letter-spacing="4" fill="{t["text"]}">{p["display"]}</text>

  <text x="28" y="158" font-family='{FONT_SANS}' font-size="13" font-weight="600" fill="{t["text_sub"]}">{escape_xml(p["role"])}</text>
  <text x="28" y="177" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">{escape_xml(p["stack"])}</text>

  <polygon points="28,191 542,191 552,201 552,220 28,220" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1"/>
  <text x="39" y="209.5" font-family='{FONT_MONO}' font-size="11" fill="{t["text"]}"><tspan fill="{t["accent"]}" font-weight="700">NOTE 01:</tspan> Alternance Syngenta · ENSITECH M2 · Freelance CodeByToma</text>

  <g transform="translate(0, 0)">
    <circle cx="706" cy="136" r="74" fill="none" stroke="{t["line_soft"]}" stroke-width="0.9"/>
    <circle cx="706" cy="136" r="56" fill="none" stroke="{t["line_soft"]}" stroke-width="0.8" stroke-dasharray="3 3"/>
    <circle cx="706" cy="136" r="34" fill="none" stroke="{t["accent"]}" stroke-width="0.9" stroke-opacity="0.7"/>
    <line x1="620" y1="136" x2="792" y2="136" stroke="{t["line_soft"]}" stroke-width="0.7" stroke-dasharray="4 3"/>
    <line x1="706" y1="52" x2="706" y2="220" stroke="{t["line_soft"]}" stroke-width="0.7" stroke-dasharray="4 3"/>

    <g class="cad-orbit">
      <path d="M 706 62 A 74 74 0 0 1 766 92" fill="none" stroke="{t["accent"]}" stroke-width="2"/>
      <circle cx="766" cy="92" r="2.8" fill="{t["accent"]}"/>
    </g>

    <text x="706" y="49" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">000°</text>
    <text x="807" y="139" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">090°</text>
    <text x="706" y="227" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">180°</text>
    <text x="604" y="139" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">270°</text>

    <g stroke="{t["text"]}" stroke-width="1.3" fill="none" stroke-linejoin="round">
      <polygon points="706,96 742,116 742,156 706,176 670,156 670,116"/>
      <polyline points="670,116 706,136 742,116"/>
      <line x1="706" y1="136" x2="706" y2="176"/>
    </g>
    <g stroke="{t["accent"]}" stroke-width="1.1" fill="{t["accent"]}" fill-opacity="0.16">
      <polygon points="706,114 724,124 724,146 706,156 688,146 688,124"/>
    </g>
    <circle cx="706" cy="136" r="3.5" fill="{t["accent"]}"/>
    <text x="588" y="54" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">FIG 1.0 · ISO CORE</text>
  </g>

  {crosshair(22, 22, t["line_soft"], 3)}
  {crosshair(824, 22, t["line_soft"], 3)}
  {crosshair(824, 220, t["line_soft"], 3)}

  <text x="26" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">AUTHOR // HANDLE</text>
  <text x="26" y="274" font-family='{FONT_SANS}' font-size="16" font-weight="800" fill="{t["text"]}">{p["author_block"]}</text>

  <line x1="224.5" y1="232.5" x2="224.5" y2="289.5" stroke="{t["line_soft"]}" stroke-width="1"/>
  <text x="240" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">FLAGSHIP SYSTEMS</text>
  <text x="240" y="274" font-family='{FONT_MONO}' font-size="16" font-weight="700" fill="{t["accent"]}">{p["flagships"]} <tspan font-size="11.5" font-weight="600" fill="{t["text_sub"]}">VERIFIED</tspan></text>

  <line x1="432.5" y1="232.5" x2="432.5" y2="289.5" stroke="{t["line_soft"]}" stroke-width="1"/>
  <text x="448" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">PUBLIC REPOSITORIES</text>
  <text x="448" y="274" font-family='{FONT_MONO}' font-size="16" font-weight="700" fill="{t["text"]}">{p["public_repos"]} <tspan font-size="11.5" font-weight="600" fill="{t["text_sub"]}">OSS REPOS</tspan></text>

  <line x1="636.5" y1="232.5" x2="636.5" y2="289.5" stroke="{t["line_soft"]}" stroke-width="1"/>
  <text x="652" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">{p["ecosystem_label"]}</text>
  <text x="652" y="274" font-family='{FONT_MONO}' font-size="16" font-weight="700" fill="{t["teal"]}">{p["ecosystem_value"]} <tspan font-size="11.5" font-weight="600" fill="{t["text_sub"]}">{p["ecosystem_sub"]}</tspan></text>
</svg>
"""


def build_button(mode: str, idx: str, label: str, width: int, primary: bool = False) -> str:
    t = THEMES[mode]
    bg = t["btn_pri_bg"] if primary else t["btn_sec_bg"]
    fg = t["btn_pri_fg"] if primary else t["text"]
    idx_fg = t["btn_pri_fg"] if primary else t["accent"]
    stroke = t["accent"] if primary else t["line"]
    b = 8
    pts = f"0.5,0.5 {width - b - 0.5},0.5 {width - 0.5},{b + 0.5} {width - 0.5},31.5 0.5,31.5"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="32" viewBox="0 0 {width} 32" role="img" aria-label="{idx} {label}">
  <polygon points="{pts}" fill="{bg}" stroke="{stroke}" stroke-width="1"/>
  <text x="12" y="20" font-family='{FONT_MONO}' font-size="11" font-weight="700" fill="{idx_fg}">[{idx}] <tspan font-weight="600" fill="{fg}">{escape_xml(label)}</tspan></text>
  <text x="{width - 12}" y="20" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{idx_fg}">&#8599;</text>
</svg>
"""


def build_section(mode: str, sec_code: str, title: str, right_tag: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="34" viewBox="0 0 846 34" role="img" aria-label="{sec_code} {title}">
  <line x1="0" y1="6.5" x2="846" y2="6.5" stroke="{t["line_soft"]}" stroke-width="1" stroke-dasharray="5 3"/>
  <polygon points="6,15 11,20 6,25 1,20" fill="{t["accent"]}"/>
  <text x="18" y="24" font-family='{FONT_MONO}' font-size="11" font-weight="700" fill="{t["accent"]}">{sec_code}</text>
  <text x="98" y="24" font-family='{FONT_SANS}' font-size="13.5" font-weight="700" letter-spacing="0.4" fill="{t["text"]}">{title}</text>
  <text x="846" y="24" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" fill="{t["text_muted"]}">[{right_tag}]</text>
</svg>
"""


def schematic_svg(kind: str, t: dict[str, str]) -> str:
    c_line = t["text"]
    c_acc = t["accent"]
    c_soft = t["line_soft"]
    c_teal = t["teal"]
    if kind == "protocols":
        # Layered network stack schematic (L1–L4)
        inner = (
            f'<rect x="332" y="62" width="56" height="12" fill="none" stroke="{c_line}" stroke-width="1.2"/>'
            f'<text x="360" y="71" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="7" fill="{c_acc}">APP</text>'
            f'<rect x="332" y="76" width="56" height="12" fill="{c_acc}" fill-opacity="0.18" stroke="{c_acc}" stroke-width="1.1"/>'
            f'<text x="360" y="85" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="7" fill="{c_line}">TLS</text>'
            f'<rect x="332" y="90" width="56" height="12" fill="none" stroke="{c_soft}" stroke-width="1.1"/>'
            f'<text x="360" y="99" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="7" fill="{c_line}">TCP</text>'
            f'<line x1="360" y1="102" x2="360" y2="112" stroke="{c_teal}" stroke-width="1.2"/>'
            f'<circle cx="360" cy="114" r="3" fill="{c_teal}"/>'
        )
    else:  # nexaframe — MVC + template engine
        inner = (
            f'<rect x="334" y="64" width="22" height="18" fill="none" stroke="{c_line}" stroke-width="1.2"/>'
            f'<text x="345" y="76" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="7" fill="{c_acc}">M</text>'
            f'<rect x="360" y="64" width="22" height="18" fill="{c_acc}" fill-opacity="0.2" stroke="{c_acc}" stroke-width="1.2"/>'
            f'<text x="371" y="76" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="7" fill="{c_line}">V</text>'
            f'<rect x="347" y="88" width="22" height="18" fill="none" stroke="{c_teal}" stroke-width="1.2"/>'
            f'<text x="358" y="100" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="7" fill="{c_teal}">C</text>'
            f'<line x1="345" y1="82" x2="358" y2="88" stroke="{c_soft}" stroke-width="0.9"/>'
            f'<line x1="371" y1="82" x2="358" y2="88" stroke="{c_soft}" stroke-width="0.9"/>'
            f'<line x1="330" y1="112" x2="390" y2="112" stroke="{c_soft}" stroke-width="0.8" stroke-dasharray="2 2"/>'
        )
    return (
        f'<rect x="322" y="56" width="76" height="64" fill="{t["schematic_bg"]}" stroke="{t["line_soft"]}" stroke-width="0.9"/>'
        f"{inner}"
        f'<text x="360" y="131" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="8" fill="{t["text_muted"]}">SCHEMATIC</text>'
    )


def build_card(
    mode: str,
    *,
    dwg: str,
    pill_w: int,
    title: str,
    link_label: str,
    line1: str,
    line2: str,
    spec: str,
    kind: str,
) -> str:
    t = THEMES[mode]
    uid = f"c-{kind}-{mode}"
    b = 7
    pts = f"14,12 {14 + pill_w - b},12 {14 + pill_w},{12 + b} {14 + pill_w},32 14,32"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="417" height="198" viewBox="0 0 417 198" role="img" aria-label="{dwg} {title}">
  <title>{dwg} {title}</title>
{grid_defs(uid, t["grid_minor"], t["grid_major"])}
  <rect x="0.5" y="0.5" width="416" height="197" fill="{t["bg"]}"/>
  <rect x="1" y="1" width="415" height="196" fill="url(#gmaj-{uid})"/>
  <rect x="0.5" y="0.5" width="416" height="197" fill="none" stroke="{t["line"]}" stroke-width="1.1"/>
  <rect x="6.5" y="6.5" width="404" height="185" fill="none" stroke="{t["line_soft"]}" stroke-width="0.7"/>

  <polygon points="{pts}" fill="{t["tag_bg"]}"/>
  <text x="22" y="25.5" font-family='{FONT_MONO}' font-size="10" font-weight="700" fill="{t["tag_fg"]}">{dwg}</text>
  <text x="398" y="25.5" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="{t["text_sub"]}">{escape_xml(link_label)} &#8599;</text>
  <line x1="14" y1="42.5" x2="402" y2="42.5" stroke="{t["line_soft"]}" stroke-width="0.9"/>

  <text x="18" y="74" font-family='{FONT_SANS}' font-size="21" font-weight="800" letter-spacing="-0.3" fill="{t["text"]}">{escape_xml(title)}</text>
  <text x="18" y="100" font-family='{FONT_SANS}' font-size="12" fill="{t["text_sub"]}">{line1}</text>
  <text x="18" y="119" font-family='{FONT_SANS}' font-size="12" fill="{t["text_sub"]}">{line2}</text>

  {schematic_svg(kind, t)}

  <line x1="14" y1="156.5" x2="402" y2="156.5" stroke="{t["line_soft"]}" stroke-width="0.9" stroke-dasharray="3 3"/>
  <text x="18" y="176" font-family='{FONT_MONO}' font-size="10" fill="{t["text_muted"]}"><tspan fill="{t["accent"]}" font-weight="700">BOM:</tspan> {spec}</text>
  <text x="398" y="176" text-anchor="end" font-family='{FONT_MONO}' font-size="11.5" font-weight="700" fill="{t["accent"]}">&#8594;</text>
</svg>
"""


def cell_frame(x: float, y: float, w: float, h: float, t: dict[str, str], uid: str, tag: str, meta: str) -> str:
    """Blueprint CAD chrome for a bento cell (local coords)."""
    return f"""
  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.1"/>
  <rect x="{x + 5}" y="{y + 5}" width="{w - 10}" height="{h - 10}" fill="none" stroke="{t["line_soft"]}" stroke-width="0.7"/>
  <text x="{x + 12}" y="{y + 18}" font-family='{FONT_MONO}' font-size="9" font-weight="700" fill="{t["accent"]}">{tag}</text>
  <text x="{x + w - 12}" y="{y + 18}" text-anchor="end" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">{meta}</text>
  <line x1="{x + 10}" y1="{y + 24}" x2="{x + w - 10}" y2="{y + 24}" stroke="{t["line_soft"]}" stroke-width="0.8"/>
"""


def build_bento_row(mode: str) -> str:
    """Compose companion (418) + coffee tile (204) + weather tile (204) = 846x160."""
    t = THEMES[mode]
    uid = f"bento-{mode}"
    gap = 10
    # 418 + 10 + 204 + 10 + 204 = 846
    w_pet, w_tile = 418, 204
    h = 160
    x0, x1, x2 = 0, w_pet + gap, w_pet + gap + w_tile + gap

    pal = {
        "O": "#F59E0B",
        "B": "#FDE68A",
        "K": "#111214",
        "W": "#FFFFFF",
        "P": "#FB7185",
        "A": t["accent"],
    }
    open_g = grid_to_paths(CAT_SPRITE_OPEN, pal, 28, 42, 5)
    closed_g = grid_to_paths(CAT_SPRITE_CLOSED, pal, 28, 42, 5)

    mug_pal = {"C": t["text"], "B": t["amber"], "W": t["bg"], "A": t["accent"]}
    mug = grid_to_paths(PIXEL_MUG, mug_pal, x1 + 78, 48, 4.2)

    msg = "Shipping clean 4-col Bento widgets."
    # wrap roughly
    msg1, msg2 = "Shipping clean 4-col", "Bento widgets."

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="160" viewBox="0 0 846 160" role="img" aria-label="DIY Bento row — Mochi companion and mini tiles">
  <title>DIY Bento row — Pixel Companion + Mini Tiles</title>
{grid_defs(uid, t["grid_minor"], t["grid_major"])}
  <style>
    @keyframes petA_{uid} {{ 0%, 78%, 100% {{ opacity: 1; }} 79%, 99% {{ opacity: 0; }} }}
    @keyframes petB_{uid} {{ 0%, 78%, 100% {{ opacity: 0; }} 79%, 99% {{ opacity: 1; }} }}
    @keyframes led_{uid} {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes steam_{uid} {{ 0% {{ transform: translateY(4px); opacity: 0; }} 45% {{ opacity: 0.95; }} 100% {{ transform: translateY(-8px); opacity: 0; }} }}
    @keyframes rain_{uid} {{ 0% {{ transform: translate(0px, -4px); opacity: 0; }} 30% {{ opacity: 1; }} 100% {{ transform: translate(-7px, 28px); opacity: 0; }} }}
    .pet-a-{uid} {{ animation: petA_{uid} 3.6s steps(1, end) infinite; }}
    .pet-b-{uid} {{ opacity: 0; animation: petB_{uid} 3.6s steps(1, end) infinite; }}
    .pet-led-{uid} {{ animation: led_{uid} 2.4s ease-in-out infinite; }}
    .ts1-{uid} {{ animation: steam_{uid} 2.4s ease-out infinite; }}
    .ts2-{uid} {{ animation: steam_{uid} 2.4s ease-out 0.8s infinite; }}
    .ts3-{uid} {{ animation: steam_{uid} 2.4s ease-out 1.6s infinite; }}
    .td0-{uid} {{ animation: rain_{uid} 1.45s linear 0.00s infinite; }}
    .td1-{uid} {{ animation: rain_{uid} 1.45s linear 0.22s infinite; }}
    .td2-{uid} {{ animation: rain_{uid} 1.45s linear 0.44s infinite; }}
    .td3-{uid} {{ animation: rain_{uid} 1.45s linear 0.66s infinite; }}
    .td4-{uid} {{ animation: rain_{uid} 1.45s linear 0.88s infinite; }}
    .td5-{uid} {{ animation: rain_{uid} 1.45s linear 1.10s infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .pet-a-{uid}, .pet-b-{uid}, .pet-led-{uid},
      .ts1-{uid}, .ts2-{uid}, .ts3-{uid},
      .td0-{uid}, .td1-{uid}, .td2-{uid}, .td3-{uid}, .td4-{uid}, .td5-{uid} {{ animation: none !important; }}
      .pet-a-{uid} {{ opacity: 1 !important; }}
      .pet-b-{uid} {{ opacity: 0 !important; }}
    }}
  </style>

  <rect width="846" height="160" fill="{t["bg"]}"/>
  <rect width="846" height="160" fill="url(#gmaj-{uid})"/>

  <!-- Cell 1: Pixel Companion 418x160 -->
  {cell_frame(x0, 0, w_pet, h, t, uid, "COMPANION", "CAT · CODING")}
  <rect x="18" y="34" width="90" height="90" fill="{t["pattern_bg"]}" stroke="{t["line"]}" stroke-width="1"/>
  <line x1="63" y1="34" x2="63" y2="124" stroke="{t["line_soft"]}" stroke-dasharray="2 3" stroke-width="0.7"/>
  <line x1="18" y1="79" x2="108" y2="79" stroke="{t["line_soft"]}" stroke-dasharray="2 3" stroke-width="0.7"/>
  <g class="pet-a-{uid}">{open_g}</g>
  <g class="pet-b-{uid}">{closed_g}</g>
  <text x="122" y="48" font-family='{FONT_SANS}' font-size="17" font-weight="700" fill="{t["text"]}">Mochi</text>
  <rect x="320" y="34" width="82" height="18" fill="{t["surface"]}" stroke="{t["line_soft"]}" stroke-width="1"/>
  <rect class="pet-led-{uid}" x="326" y="40" width="5" height="5" fill="{t["tertiary"]}" shape-rendering="crispEdges"/>
  <text x="335" y="46.5" font-family='{FONT_MONO}' font-size="9" font-weight="700" fill="{t["text"]}">CODING</text>
  <rect x="122" y="58" width="276" height="44" fill="{t["surface"]}" stroke="{t["line_soft"]}" stroke-width="1"/>
  <polygon points="116,76 123,71 123,81" fill="{t["surface"]}" stroke="{t["line_soft"]}" stroke-width="1"/>
  <rect x="122" y="72" width="2" height="9" fill="{t["surface"]}"/>
  <text x="133" y="76" font-family='{FONT_SANS}' font-size="11.5" fill="{t["text_sub"]}">{escape_xml(msg1)}</text>
  <text x="133" y="92" font-family='{FONT_SANS}' font-size="11.5" fill="{t["text_sub"]}">{escape_xml(msg2)}</text>
  <text x="122" y="122" font-family='{FONT_MONO}' font-size="10" fill="{t["text_muted"]}">LV.08 · DESK COMPANION</text>

  <!-- Cell 2: Mini Tile Coffee 204x160 -->
  {cell_frame(x1, 0, w_tile, h, t, uid + "c", "BREW", "HOT")}
  <rect x="{x1 + 14}" y="32" width="176" height="74" fill="{t["surface"]}" stroke="{t["line_soft"]}" stroke-width="1"/>
  <g fill="{t["accent"]}" shape-rendering="crispEdges">
    <rect class="ts1-{uid}" x="{x1 + 88}" y="40" width="3" height="9"/>
    <rect class="ts2-{uid}" x="{x1 + 100}" y="37" width="3" height="11"/>
    <rect class="ts3-{uid}" x="{x1 + 112}" y="40" width="3" height="9"/>
  </g>
  {mug}
  <line x1="{x1 + 40}" y1="100" x2="{x1 + 164}" y2="100" stroke="{t["line"]}" stroke-width="1.3"/>
  <text x="{x1 + 102}" y="128" text-anchor="middle" font-family='{FONT_SANS}' font-size="13" font-weight="700" fill="{t["text"]}">Hot Brew</text>
  <text x="{x1 + 102}" y="144" text-anchor="middle" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">CAFFEINE · 92%</text>

  <!-- Cell 3: Mini Tile Weather 204x160 -->
  {cell_frame(x2, 0, w_tile, h, t, uid + "w", "RAIN", "SKY")}
  <rect x="{x2 + 14}" y="32" width="176" height="74" fill="{t["pattern_bg"]}" stroke="{t["line"]}" stroke-width="1"/>
  <rect x="{x2 + 56}" y="42" width="92" height="13" fill="{t["line"]}"/>
  <rect x="{x2 + 72}" y="36" width="54" height="9" fill="{t["line"]}"/>
  <line class="td0-{uid}" x1="{x2 + 58}" y1="60" x2="{x2 + 54}" y2="70" stroke="{t["accent"]}" stroke-width="1.9"/>
  <line class="td1-{uid}" x1="{x2 + 76}" y1="60" x2="{x2 + 72}" y2="70" stroke="{t["secondary"]}" stroke-width="1.9"/>
  <line class="td2-{uid}" x1="{x2 + 94}" y1="60" x2="{x2 + 90}" y2="70" stroke="{t["accent"]}" stroke-width="1.9"/>
  <line class="td3-{uid}" x1="{x2 + 112}" y1="60" x2="{x2 + 108}" y2="70" stroke="{t["secondary"]}" stroke-width="1.9"/>
  <line class="td4-{uid}" x1="{x2 + 130}" y1="60" x2="{x2 + 126}" y2="70" stroke="{t["accent"]}" stroke-width="1.9"/>
  <line class="td5-{uid}" x1="{x2 + 148}" y1="60" x2="{x2 + 144}" y2="70" stroke="{t["secondary"]}" stroke-width="1.9"/>
  <line x1="{x2 + 102}" y1="32" x2="{x2 + 102}" y2="106" stroke="{t["line"]}" stroke-opacity="0.2" stroke-width="1"/>
  <line x1="{x2 + 14}" y1="69" x2="{x2 + 190}" y2="69" stroke="{t["line"]}" stroke-opacity="0.2" stroke-width="1"/>
  <text x="{x2 + 102}" y="128" text-anchor="middle" font-family='{FONT_SANS}' font-size="13" font-weight="700" fill="{t["text"]}">Rainy Compile</text>
  <text x="{x2 + 102}" y="144" text-anchor="middle" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">SHANGHAI · 19°C</text>
</svg>
"""


def build_about_strip(mode: str) -> str:
    t = THEMES[mode]
    uid = f"about-{mode}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="72" viewBox="0 0 846 72" role="img" aria-label="About — Toma Chang">
  <title>About — Toma Chang</title>
{grid_defs(uid, t["grid_minor"], t["grid_major"])}
  <rect x="0.5" y="0.5" width="845" height="71" fill="{t["bg"]}"/>
  <rect x="1" y="1" width="844" height="70" fill="url(#gmaj-{uid})"/>
  <rect x="0.5" y="0.5" width="845" height="71" fill="none" stroke="{t["line"]}" stroke-width="1"/>
  <text x="18" y="24" font-family='{FONT_MONO}' font-size="10" font-weight="700" letter-spacing="1" fill="{t["accent"]}">SEC. 0 // À PROPOS</text>
  <text x="18" y="44" font-family='{FONT_SANS}' font-size="12.5" fill="{t["text"]}">En alternance chez Syngenta (Assistant Chef de Projet) · M2 Lead Developer Full-Stack · ENSITECH SQY</text>
  <text x="18" y="62" font-family='{FONT_SANS}' font-size="12" fill="{t["text_sub"]}">Full-stack + gestion de projet — disponible via CodeByToma pour sites et apps sur mesure.</text>
</svg>
"""


def validate_svg(content: str, path: Path) -> None:
    ET.fromstring(content)
    if "<script" in content.lower():
        raise ValueError(f"script tag found in {path}")
    if re.search(r'<image[^>]+href=["\']https?://', content, re.I):
        raise ValueError(f"external image href found in {path}")
    if "@keyframes" in content and "prefers-reduced-motion" not in content:
        raise ValueError(f"missing prefers-reduced-motion in {path}")


def leak_scan(text: str, path: Path) -> list[str]:
    hits: list[str] = []
    for pat in DEMO_LEAK_PATTERNS:
        if re.search(pat, text, re.I):
            hits.append(f"{path.name}: {pat}")
    return hits


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    files: dict[str, str] = {}

    for mode in ("light", "dark"):
        files[f"hero-{mode}.svg"] = build_hero(mode)
        files[f"about-{mode}.svg"] = build_about_strip(mode)
        files[f"btn-portfolio-{mode}.svg"] = build_button(mode, "01", "codebytoma.dev", 168, primary=True)
        files[f"btn-cv-{mode}.svg"] = build_button(mode, "02", "CV Designr", 136)
        files[f"btn-linkedin-{mode}.svg"] = build_button(mode, "03", "LinkedIn", 128)
        files[f"btn-github-{mode}.svg"] = build_button(mode, "04", "@CHANG-Toma", 148)
        files[f"sec-work-{mode}.svg"] = build_section(
            mode, "SEC. A-A", "SELECTED SYSTEMS &amp; MODULES", "02 UNITS · SCALE 1:1"
        )
        files[f"sec-widgets-{mode}.svg"] = build_section(
            mode, "SEC. W-W", "DIY BENTO WIDGETS", "4-COL · 846×160"
        )
        files[f"sec-activity-{mode}.svg"] = build_section(
            mode, "SEC. B-B", "CONTRIBUTION TELEMETRY", "SNAKE · DAILY"
        )
        files[f"card-protocols-{mode}.svg"] = build_card(
            mode,
            dwg="DWG-01 · NET PROTOCOLS",
            pill_w=178,
            title="Protocols",
            link_label="protocols.codebytoma.fr",
            line1="Schémas interactifs pour apprendre",
            line2="DNS, HTTPS et la stack réseau web.",
            spec="TypeScript · MCP · DNS · HTTPS · 1 ★",
            kind="protocols",
        )
        files[f"card-nexaframe-{mode}.svg"] = build_card(
            mode,
            dwg="DWG-02 · PHP CMF",
            pill_w=148,
            title="NexaFrame",
            link_label="CHANG-Toma/NexaFrame",
            line1="CMF PHP8 MVC from scratch — templates",
            line2="personnalisés et composants SCSS.",
            spec="PHP8 · MVC · Templating · SCSS · OSS",
            kind="nexaframe",
        )
        files[f"widget-bento-row-{mode}.svg"] = build_bento_row(mode)

    leaks: list[str] = []
    for fname, content in files.items():
        path = ASSETS / fname
        validate_svg(content, path)
        leaks.extend(leak_scan(content, path))
        path.write_text(content, encoding="utf-8", newline="\n")

    if leaks:
        raise SystemExit("Demo leakage detected:\n" + "\n".join(leaks))

    print(f"[blueprint-cad] Generated and XML-validated {len(files)} SVGs → {ASSETS}")


if __name__ == "__main__":
    main()
