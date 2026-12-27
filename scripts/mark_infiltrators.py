#!/usr/bin/env python3
"""将渗透单位标记为 category=infiltrator，并写入 data/units.json。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from parse_entries import is_infiltrator_unit  # noqa: E402
from infer_tier import apply_tiers  # noqa: E402

OUT = ROOT / "data" / "units.json"


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    units = data["units"]
    count = 0
    for u in units:
        if u.get("category") == "hero":
            continue
        if is_infiltrator_unit(u):
            u["category"] = "infiltrator"
            u["subtype"] = "infantry"
            count += 1
    apply_tiers(units)
    data["count"] = len(units)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Marked {count} infiltrator units in {OUT}")


if __name__ == "__main__":
    main()