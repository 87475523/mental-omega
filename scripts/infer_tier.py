#!/usr/bin/env python3
"""根据训练/生产前提推断心灵终结单位科技等级 T1–T4。"""
from __future__ import annotations

import re

# 官网与维基公认的史诗级（T4）单位
BEHEMOTH_NAMES = frozenset(
    {
        "百夫长攻城机甲",
        "M.A.D.M.A.N.",
        "空中要塞伊利卡拉",
        "机械造物",
    }
)

# 渗透步兵（T3）；其余渗透科技单位归入 T4
SPY_T3_NAMES = frozenset({"间谍", "破坏者", "渗透者", "千里眼机器人"})

T4_EPIC_NAMES = BEHEMOTH_NAMES

T3_KEYWORDS = (
    "科技中心",
    "作战实验室",
    "宫殿",
    "原子核心",
    "实验室",
    "研究组件",
    "扩展模组",
    "实验型传送平台",
    "枢纽组件",
    "墨丘利/防指部",
    "化学研究组件",
    "心灵研究组件",
    "基因研究组件",
)

T2_KEYWORDS = (
    "军械库",
    "战地情报局",
    "雷达站",
    "空军指挥部",
    "空军基地",
    "合成缸",
    "雷达旋塔",
    "潘多拉枢纽",
    "纳米纤维织机",
    "网络核心",
    "穿云尖塔",
    "墨丘利卫星系统终端",
    "防御指挥部",
    "控制中心",
    "机器人控制中心",
)


def _parse_cost(cost: str) -> int:
    m = re.search(r"\d+", str(cost or ""))
    return int(m.group()) if m else 0


DEFENSE_T3_NAMES = (
    "光棱塔",
    "巨炮",
    "磁爆线圈",
    "地锤防御装置",
    "休伯利安防空炮",
    "火控穹顶",
    "心灵感应装置",
    "毒刺防御建筑",
    "蔚蓝防御塔",
    "加速旋塔",
)


def infer_tier(unit: dict) -> int | None:
    name = unit.get("name", "")
    pre = (unit.get("prerequisite") or "").replace(" ", "")
    traits = unit.get("traits") or []
    category = unit.get("category", "")

    if category == "campaign":
        return None

    if category == "superweapon":
        return 3

    if category == "infiltrator":
        if unit.get("infiltratorKind") == "stolen":
            return 3
        if any(k in pre for k in T3_KEYWORDS):
            return 3
        if any(k in pre for k in T2_KEYWORDS):
            return 2
        return 2

    if category == "building":
        if unit.get("faction") == "neutral":
            return 2
        if any(k in name for k in ("建造场",)):
            return 1
        if any(k in pre for k in T3_KEYWORDS):
            return 3
        if any(k in pre for k in T2_KEYWORDS):
            return 2
        if "实验室" in name or "科技中心" in name or "宫殿" in name:
            return 3
        if any(k in name for k in ("兵营", "发电厂", "精炼厂", "反应炉", "发电")):
            return 1
        return 2

    if category == "defense":
        if unit.get("faction") == "neutral":
            return 2
        if any(k in name for k in DEFENSE_T3_NAMES):
            return 3
        if any(k in pre for k in T3_KEYWORDS):
            return 3
        if "兵营" in pre and "+" not in pre:
            return 1
        if any(k in pre for k in T2_KEYWORDS) or "+" in pre:
            return 2
        return 1

    if name.startswith("支援技能"):
        return None

    if name in T4_EPIC_NAMES:
        return 4
    if any("生产上限：1" in t for t in traits) and _parse_cost(unit.get("cost", "")) >= 3000:
        if name != "斯大林之拳":
            return 4

    if category == "hero":
        return 3

    if any(k in pre for k in T3_KEYWORDS):
        return 3

    if pre == "空军指挥部":
        return 2

    if any(k in pre for k in T2_KEYWORDS):
        return 2

    if not pre:
        return None

    if "+" not in pre and "/" not in pre:
        return 1

    if "矿石精炼厂" in pre:
        return 1

    if "+" in pre:
        return 2

    return 1


def infer_tier_band(unit: dict) -> str | None:
    """图鉴科技等级筛选：T1–T3 / T4渗透 / 巨兽 / 战役。"""
    if unit.get("category") == "campaign":
        return "campaign"
    name = unit.get("name", "")
    if name in BEHEMOTH_NAMES:
        return "behemoth"
    if unit.get("category") == "infiltrator":
        if name in SPY_T3_NAMES or unit.get("infiltratorKind") == "spy":
            return "3"
        return "infiltrator"
    tier = infer_tier(unit)
    if tier in (1, 2, 3):
        return str(tier)
    if tier == 4:
        return "behemoth"
    return None


def apply_tiers(units: list[dict]) -> None:
    for u in units:
        u["tier"] = infer_tier(u)
        u["tierBand"] = infer_tier_band(u)