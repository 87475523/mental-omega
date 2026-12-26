#!/usr/bin/env python3
"""从 tech_structures 页面补全中立科技建筑图片并写入 units.json。"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from fetch_units import (  # noqa: E402
    attach_images,
    build_image_map,
    cache_image,
    fetch,
    html_to_text,
    parse_defense_page,
    parse_structure_page,
)

UNITS_PATH = ROOT / "data" / "units.json"
TECH_URL = "https://www.mentalomega.com/ch/index.php?page=tech_structures"

# 页面表头与图鉴名称不一致时的别名
NAME_ALIASES = {
    "科技医院": "（战地）科技医院",
    "战地科技医院": "（战地）科技医院",
}


def apply_alias_to_image_map(imap: dict) -> None:
    for src, dst in NAME_ALIASES.items():
        if src in imap and dst not in imap:
            imap[dst] = imap[src]


def main() -> None:
    print(f"Fetching {TECH_URL}...")
    raw = fetch(TECH_URL)
    image_map = build_image_map(raw)
    apply_alias_to_image_map(image_map)
    print(f"  image entries: {len(image_map)}")

    text = html_to_text(raw)
    parsed = parse_structure_page(text, "neutral") + parse_defense_page(
        text, "neutral", "tech_defense"
    )
    attach_images(parsed, image_map)
    by_name = {u["name"]: u for u in parsed}

    data = json.loads(UNITS_PATH.read_text(encoding="utf-8"))
    updated = 0
    for u in data.get("units", []):
        if u.get("faction") != "neutral":
            continue
        src = by_name.get(u.get("name"))
        if not src:
            print(f"  warn: no page match for {u.get('name')}")
            continue
        for key in ("image", "imageCameo", "imageRemote", "imageCameoRemote"):
            if src.get(key):
                u[key] = src[key]
        if u.get("imageRemote"):
            u["image"] = cache_image(u["imageRemote"])
        if u.get("imageCameoRemote"):
            u["imageCameo"] = cache_image(u["imageCameoRemote"])
        elif u.get("imageRemote") and not u.get("imageCameoRemote"):
            u["imageCameo"] = u["image"]
        updated += 1
        print(f"  ok {u['name']} -> {u.get('imageCameo') or u.get('image')}")

    UNITS_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Updated {updated} neutral units in {UNITS_PATH}")


if __name__ == "__main__":
    main()