#!/usr/bin/env python3
"""Strict XML + demo-leakage validation for Blueprint CAD assets."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = ["Furina-he", "NeverGiveUp", "cloudlink", "openpet", "myfurina"]


def main() -> None:
    assets = sorted((ROOT / "assets").glob("*.svg"))
    assert assets, "no assets"
    bad: list[str] = []
    for path in assets:
        text = path.read_text(encoding="utf-8")
        ET.fromstring(text)
        if "<script" in text.lower():
            bad.append(f"script: {path.name}")
        if re.search(r'<image[^>]+href=["\']https?://', text, re.I):
            bad.append(f"external image: {path.name}")
        if "@keyframes" in text and "prefers-reduced-motion" not in text:
            bad.append(f"missing reduced-motion: {path.name}")
        for token in FORBIDDEN:
            if token.lower() in text.lower():
                bad.append(f"leak {token}: {path.name}")
        for match in re.finditer(r"([\w.-]*blessc\.com)", text, re.I):
            host = match.group(1)
            if host.lower() != "gitskins.blessc.com":
                bad.append(f"leak {host}: {path.name}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for token in FORBIDDEN:
        if token.lower() in readme.lower():
            bad.append(f"leak {token}: README.md")
    for match in re.finditer(r"([\w.-]*blessc\.com)", readme, re.I):
        host = match.group(1)
        if host.lower() != "gitskins.blessc.com":
            bad.append(f"leak {host}: README.md")

    if bad:
        raise SystemExit("Validation failed:\n- " + "\n- ".join(bad))
    print(f"OK: {len(assets)} SVGs + README — XML valid, zero demo leakage")


if __name__ == "__main__":
    main()
