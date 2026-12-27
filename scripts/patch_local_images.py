#!/usr/bin/env python3
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from infer_tier import apply_tiers  # noqa: E402
p = ROOT / "data" / "units.json"
data = json.loads(p.read_text(encoding="utf-8"))


def local_path(url: str) -> str:
    if not url:
        return ""
    if url.startswith("assets/"):
        return url
    name = url.split("?")[0].rsplit("/", 1)[-1]
    if (ROOT / "assets" / "img" / "units" / name).is_file():
        return f"assets/img/units/{name}"
    return url


for u in data["units"]:
    u.setdefault(
        "imageRemote",
        u.get("imageRemote") or (u.get("image", "") if str(u.get("image", "")).startswith("http") else ""),
    )
    u.setdefault(
        "imageCameoRemote",
        u.get("imageCameoRemote")
        or (u.get("imageCameo", "") if str(u.get("imageCameo", "")).startswith("http") else ""),
    )
    u["image"] = local_path(u.get("imageRemote") or u.get("image", ""))
    u["imageCameo"] = local_path(u.get("imageCameoRemote") or u.get("imageCameo", ""))
    if any("训练上限" in t for t in u.get("traits", [])):
        u["category"] = "hero"

apply_tiers(data["units"])

p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(sum(1 for u in data["units"] if u["image"].startswith("assets/")), "/", len(data["units"]))