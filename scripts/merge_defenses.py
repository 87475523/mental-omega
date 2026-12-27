#!/usr/bin/env python3
"""仅抓取防御建筑并合并进 data/units.json（不重抓战斗单位）。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import fetch_units as fu  # noqa: E402
from infer_tier import apply_tiers  # noqa: E402

OUT = fu.OUT


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    kept = [u for u in data["units"] if u.get("category") != "defense"]
    defenses: list[dict] = []
    seen = {u["id"] for u in kept}

    for faction, url, section in fu.DEFENSE_PAGES:
        print(f"Fetching {url}...")
        raw = fu.fetch(url)
        images = fu.build_image_map(raw)
        text = fu.html_to_text(raw)
        parsed = fu.parse_defense_page(text, faction, section)
        fu.attach_images(parsed, images)
        for u in parsed:
            if u["id"] in seen:
                u["id"] = f"{u['id']}-{len(seen)}"
            seen.add(u["id"])
            defenses.append(u)
        print(f"  -> {len(parsed)}")

    all_units = kept + defenses
    for u in all_units:
        u.setdefault("power", "")
    fu.localize_images(all_units)
    apply_tiers(all_units)
    for u in all_units:
        if any("训练上限" in t for t in u.get("traits", [])):
            u["category"] = "hero"

    data["units"] = all_units
    data["count"] = len(all_units)
    data["fetchedAt"] = __import__("datetime").datetime.now().isoformat(timespec="seconds")
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Total {len(all_units)} entries ({len(defenses)} defenses)")


if __name__ == "__main__":
    main()