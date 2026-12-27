#!/usr/bin/env python3
"""抓取常规建筑与中立科技建筑，合并进 data/units.json。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import fetch_units as fu  # noqa: E402
from infer_tier import apply_tiers  # noqa: E402
from normalize_roles import apply_role_normalization  # noqa: E402

OUT = fu.OUT


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    kept = [u for u in data["units"] if u.get("category") != "building"]
    buildings: list[dict] = []
    seen = {u["id"] for u in kept}

    for faction, url in fu.STRUCTURE_PAGES:
        print(f"Fetching {url}...")
        raw = fu.fetch(url)
        images = fu.build_image_map(raw)
        text = fu.html_to_text(raw)
        parsed = fu.parse_structure_page(text, faction)
        fu.attach_images(parsed, images)
        for u in parsed:
            if u["id"] in seen:
                u["id"] = f"{u['id']}-{len(seen)}"
            seen.add(u["id"])
            buildings.append(u)
        print(f"  -> {len(parsed)}")

    all_units = kept + buildings
    for u in all_units:
        u.setdefault("power", "")
    fu.localize_images(buildings)
    apply_tiers(all_units)
    apply_role_normalization(all_units)

    data["units"] = all_units
    data["count"] = len(all_units)
    data["fetchedAt"] = __import__("datetime").datetime.now().isoformat(timespec="seconds")
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(all_units)} units ({len(buildings)} buildings) to {OUT}")


if __name__ == "__main__":
    main()