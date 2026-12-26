#!/usr/bin/env python3
"""从官网步兵页补回被误删的四大渗透步兵。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import fetch_units as fu  # noqa: E402
from infer_tier import apply_tiers  # noqa: E402

OUT = fu.OUT

SPY_PAGES = [
    p for p in fu.PAGES if p[1] == "infantry"
]


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    units = data["units"]
    by_id = {u["id"] for u in units}

    added: list[dict] = []
    for faction, _kind, url in SPY_PAGES:
        print(f"Fetching {url}...")
        raw = fu.fetch(url)
        images = fu.build_image_map(raw)
        text = fu.html_to_text(raw)
        parsed = fu.parse_combat_page(text, faction, "infantry")
        fu.attach_images(parsed, images)
        for u in parsed:
            if u.get("category") == "infiltrator" and u["id"] not in by_id:
                added.append(u)
                by_id.add(u["id"])
                print(f"  + {u['name']}")

    if not added:
        print("No missing spy infiltrators found.")
        return

    fu.localize_images(added)
    all_units = units + added
    apply_tiers(all_units)
    data["units"] = all_units
    data["count"] = len(all_units)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Added {len(added)} spies, total {len(all_units)}")


if __name__ == "__main__":
    main()