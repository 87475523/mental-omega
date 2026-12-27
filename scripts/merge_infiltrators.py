#!/usr/bin/env python3
"""合并渗透步兵与渗透科技单位（stolen_tech 页）到 data/units.json。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import fetch_units as fu  # noqa: E402
from infer_tier import apply_tiers  # noqa: E402
from parse_entries import is_infiltrator_unit  # noqa: E402

OUT = fu.OUT


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    kept = [u for u in data["units"] if not str(u.get("id", "")).startswith("stolen-")]
    for u in kept:
        if u.get("category") == "infiltrator" and u.get("infiltratorKind") == "stolen":
            continue
        if u.get("category") == "infiltrator" and u.get("infiltratorKind") != "spy":
            u["category"] = "infantry"
    spy_count = 0
    for u in kept:
        if u.get("category") == "hero":
            continue
        if is_infiltrator_unit(u):
            u["category"] = "infiltrator"
            u["subtype"] = "infantry"
            u["infiltratorKind"] = "spy"
            spy_count += 1

    seen = {u["id"] for u in kept}

    print(f"Fetching {fu.STOLEN_TECH_URL}...")
    raw = fu.fetch(fu.STOLEN_TECH_URL)
    images = fu.build_image_map(raw)
    text = fu.html_to_text(raw)
    stolen = fu.parse_stolen_tech_page(text)
    fu.attach_images(stolen, images)
    for u in stolen:
        if u["id"] in seen:
            u["id"] = f"{u['id']}-{len(seen)}"
        seen.add(u["id"])

    all_units = kept + stolen
    fu.localize_images(stolen)
    apply_tiers(all_units)

    data["units"] = all_units
    data["count"] = len(all_units)
    data["fetchedAt"] = __import__("datetime").datetime.now().isoformat(timespec="seconds")
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(all_units)} units ({spy_count} spy + {len(stolen)} stolen-tech) to {OUT}"
    )


if __name__ == "__main__":
    main()