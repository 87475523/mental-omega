#!/usr/bin/env python3
"""图鉴三级分类：建筑六类 / 作战单位（军种 × 步兵·装甲·英雄）。"""
from __future__ import annotations

import re
from typing import Any

BUILDING_TYPE_KEYS = ("production", "tech", "power", "resource", "defense", "superweapon")
COMBAT_BRANCH_KEYS = ("army", "air", "navy")
COMBAT_ROLE_KEYS = ("infantry", "armor", "hero")

BUILDING_OVERRIDES: dict[str, str] = {
    "心灵研究组件/化学研究组件/基因研究组件": "tech",
    "网络核心/穿云尖塔/纳米纤维织机扩展模组": "tech",
    "厄普西隆雷格机动前哨站": "defense",
}


def _blob(unit: dict) -> str:
    return " ".join(
        [
            unit.get("name") or "",
            unit.get("role") or "",
            unit.get("prerequisite") or "",
        ]
    )


def is_flying_infantry(unit: dict) -> bool:
    if unit.get("category") != "infantry":
        return False
    speed = unit.get("speed") or ""
    return bool(re.search(r"飞行|喷气", speed))


def classify_building_type(unit: dict) -> str:
    if unit.get("category") == "superweapon":
        return "superweapon"
    if unit.get("category") == "defense":
        return "defense"
    name = unit.get("name") or ""
    if name in BUILDING_OVERRIDES:
        return BUILDING_OVERRIDES[name]

    role = unit.get("role") or ""
    text = _blob(unit)

    if re.search(r"电力|发电|核能", role) or re.search(r"发电厂|反应炉|风箱|核电站|发电", name):
        return "power"

    if re.search(r"资源|采集|收集|资金收入|经济支援建筑|精炼厂|提纯器|钻油井|银行", role + name):
        return "resource"

    if re.search(
        r"高级科技|支援技能|提供科技|提供高级科技|秘密科技|解锁秘密|研究组件|扩展模组|"
        r"科技中心|作战实验室|原子核心|宫殿|雷达|网络核心|穿云尖塔|纳米纤维|潘多拉枢纽|"
        r"墨丘利|空降控制|机器人控制|防御指挥部|实验型传送|防空鸟巢|信号抑制",
        text,
    ):
        return "tech"

    if re.search(
        r"训练|生产|制造|停放|克隆|回收|部署|空降|维修|扩建|扩张|援军|机库|船坞|工厂|兵营|建造场|机场|跑道",
        role + name,
    ):
        return "production"

    if re.search(r"电力", unit.get("power") or ""):
        pass

    return "production"


def classify_combat_branch(unit: dict) -> str:
    cat = unit.get("category") or ""
    sub = unit.get("subtype") or ""

    if cat == "hero":
        if sub == "air":
            return "air"
        if sub == "naval":
            return "navy"
        return "army"

    if cat == "infantry":
        return "air" if is_flying_infantry(unit) else "army"

    if cat in ("vehicle", "infiltrator", "campaign"):
        if sub == "air":
            return "air"
        if sub == "naval":
            return "navy"
        return "army"

    return "army"


def classify_combat_role(unit: dict) -> str:
    cat = unit.get("category") or ""
    if cat == "hero":
        return "hero"
    if cat == "infantry":
        return "infantry"
    if cat == "infiltrator" and unit.get("infiltratorKind") == "spy":
        return "infantry"
    return "armor"


def apply_catalog_taxonomy(unit: dict) -> dict[str, str]:
    cat = unit.get("category") or ""
    if cat in ("building", "defense", "superweapon"):
        btype = classify_building_type(unit)
        out = {
            "catalogKind": "building",
            "buildingType": btype,
        }
    else:
        out = {
            "catalogKind": "combat",
            "combatBranch": classify_combat_branch(unit),
            "combatRole": classify_combat_role(unit),
        }
    return out


def apply_catalog_to_units(units: list[dict]) -> int:
    n = 0
    for u in units:
        meta = apply_catalog_taxonomy(u)
        for k, v in meta.items():
            if u.get(k) != v:
                u[k] = v
                n += 1
        for drop in ("buildingType", "combatBranch", "combatRole"):
            if drop not in meta and drop in u:
                del u[drop]
                n += 1
    return n


def audit_naval_vehicles(units: list[dict]) -> list[str]:
    """载具标注为陆军但生产前提需要海军船坞的异常情况。"""
    issues: list[str] = []
    for u in units:
        if u.get("category") not in ("vehicle", "infiltrator", "campaign"):
            continue
        if u.get("infiltratorKind") == "spy":
            continue
        pre = u.get("prerequisite") or ""
        if "海军船坞" not in pre:
            continue
        if u.get("subtype") != "naval":
            issues.append(f"{u['name']}: subtype={u.get('subtype')!r}, prereq naval")
        elif u.get("combatBranch") != "navy":
            issues.append(f"{u['name']}: branch={u.get('combatBranch')!r}, expected navy")
    return issues


def audit_units(units: list[dict]) -> None:
    from collections import Counter

    bk = Counter(u.get("buildingType") for u in units if u.get("catalogKind") == "building")
    cb = Counter(
        (u.get("combatBranch"), u.get("combatRole"))
        for u in units
        if u.get("catalogKind") == "combat"
    )
    print("building types:", dict(bk))
    print("combat branch×role:", dict(cb))