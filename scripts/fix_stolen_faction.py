#!/usr/bin/env python3
"""修正 JSON 中渗透科技单位的建造阵营与 id。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from parse_entries import apply_stolen_infiltrator_meta  # noqa: E402

OUT = ROOT / "data" / "units.json"


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    seen: set[str] = set()
    for u in data["units"]:
        if u.get("infiltratorKind") != "stolen":
            seen.add(u["id"])
            continue
        apply_stolen_infiltrator_meta(u)
        u["id"] = f"stolen-{u['faction']}-{u['name']}"
        if u["id"] in seen:
            u["id"] = f"{u['id']}-dup"
        seen.add(u["id"])

    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Fixed stolen infiltrator factions.")


if __name__ == "__main__":
    main()