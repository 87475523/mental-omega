#!/usr/bin/env python3
"""向 data/units.json 追加特殊条目（如战役史诗单位）。"""
from __future__ import annotations

import json
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "units.json"
IMG = ROOT / "assets" / "img" / "units" / "paradox_engine.png"

PARADOX_ENGINE = {
    "id": "allied-悖论引擎",
    "name": "悖论引擎",
    "faction": "allied",
    "factionZh": "盟军",
    "category": "campaign",
    "subtype": "air",
    "subfaction": "同盟国联军",
    "cost": "5000",
    "speed": "7（飞行）",
    "power": "",
    "hp": "5000",
    "armor": "重型飞行器",
    "prerequisite": "命运科技机库（战役专属，第二幕组装）",
    "role": "巨型空中要塞、盟军移动总部",
    "weapon": "光棱折射器（×6）/「美杜莎」对空导弹巢（×6）",
    "range": "18",
    "traits": [
        "战役专属史诗单位（仅在盟军第二幕登场）",
        "支援能力：时间静止（冻结全场敌军约120秒）",
        "内部「口袋空间」可容纳部队，并配合超时空传送仪输送援军",
        "可以在移动中攻击",
        "免疫心灵控制",
        "免疫爆裂屏障",
        "自动回复耐久度",
        "转向速度：2（飞行）",
        "视野范围：18",
        "建造：命运科技 / SteinsTech 机库（战役）",
    ],
    "description": (
        "悖论引擎是心灵终结第二幕中同盟国联军的空中移动总部与王牌，由命运科技（SteinsTech）与金川工业联合打造的「悖论计划」"
        "产物。这艘巨型空中战舰装备六座光棱折射器与美杜莎导弹巢，可对地面与空中目标作战；其核心能力「时间静止」能让敌军陷入时间停滞，"
        "为盟军创造决定性的进攻窗口。引擎内部通过超时空压缩技术形成远大于本体的口袋空间，可停泊部队并由搭载的超时空传送仪实施奇袭。"
        "在南极决战剧情中，悖论引擎对心灵终结仪发动最终冲击，成为整个盟军战役线的象征性史诗单位。"
        "资料参考 Mental Omega Wiki 与官网鸣谢页（建模 AstralXYZ / 体素 Mevitar）。"
    ),
    "image": "",
    "imageCameo": "",
    "imageRemote": "",
    "imageCameoRemote": "",
    "source": "moapyr.miraheze.org",
    "tier": 4,
}

IMAGE_CANDIDATES = [
    "https://media.moddb.com/images/mods/1/5/4016/f_paradox.png",
]


def download_image() -> str:
    IMG.parent.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()
    headers = {"User-Agent": "MentalOmegaCodex/1.0"}
    for url in IMAGE_CANDIDATES:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
                data = resp.read()
                if len(data) < 1000 or b"html" in data[:200].lower():
                    continue
                IMG.write_bytes(data)
                return "assets/img/units/paradox_engine.png"
        except OSError:
            continue
    return ""


def build_paradox_entry() -> dict:
    img = download_image()
    entry = dict(PARADOX_ENGINE)
    remote = IMAGE_CANDIDATES[0]
    entry["imageRemote"] = remote
    entry["imageCameoRemote"] = remote
    if img:
        entry["image"] = img
        entry["imageCameo"] = img
    else:
        entry["image"] = remote
        entry["imageCameo"] = remote
    return entry


def merge_special_units(units: list[dict]) -> None:
    units[:] = [u for u in units if u.get("id") != PARADOX_ENGINE["id"]]
    units.append(build_paradox_entry())


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    merge_special_units(data["units"])
    data["count"] = len(data["units"])
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    pe = next(u for u in data["units"] if u["id"] == PARADOX_ENGINE["id"])
    print(f"Added 悖论引擎 (total {data['count']}), image={pe['image']}")


if __name__ == "__main__":
    main()