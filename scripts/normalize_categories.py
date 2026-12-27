#!/usr/bin/env python3
"""校验并修正 units.json 中的 category / subtype 归类。"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from classify_catalog import apply_catalog_to_units, audit_naval_vehicles, audit_units  # noqa: E402
from fetch_units import apply_unit_subtypes  # noqa: E402
from infer_tier import apply_tiers  # noqa: E402
from parse_entries import is_infiltrator_unit  # noqa: E402

OUT = ROOT / "data" / "units.json"


def fix_infiltrator_spy_flags(units: list[dict]) -> int:
    n = 0
    for u in units:
        if u.get("category") == "hero":
            continue
        is_spy = is_infiltrator_unit(u)
        if is_spy:
            if u.get("category") != "infiltrator" or u.get("infiltratorKind") != "spy":
                u["category"] = "infiltrator"
                u["infiltratorKind"] = "spy"
                n += 1
        elif u.get("infiltratorKind") == "spy":
            u["category"] = "infantry"
            u.pop("infiltratorKind", None)
            n += 1
    return n


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    units = data["units"]

    spy_fix = fix_infiltrator_spy_flags(units)
    sub_fix = apply_unit_subtypes(units)
    catalog_fix = apply_catalog_to_units(units)
    apply_tiers(units)

    data["count"] = len(units)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    pairs = Counter((u.get("category"), u.get("subtype")) for u in units)
    print("=== category × subtype ===")
    for (c, s), cnt in sorted(pairs.items(), key=lambda x: (-x[1], str(x[0]))):
        print(f"  {cnt:4}  {c} / {s}")
    bands = Counter(u.get("tierBand") for u in units)
    print("tier bands:", dict(bands))
    naval_issues = audit_naval_vehicles(units)
    if naval_issues:
        print("naval audit issues:", naval_issues)
    else:
        print("naval audit: ok")
    audit_units(units)
    print(f"spy flags adjusted: {spy_fix}, subtype updated: {sub_fix}, catalog fields: {catalog_fix}")


if __name__ == "__main__":
    main()