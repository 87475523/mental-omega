#!/usr/bin/env python3
"""将单位「作用」统一为 反建筑 / 反步兵 / 反装甲 / 反空军（含原反海军）。"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "units.json"

ORDER = ("反建筑", "反步兵", "反装甲", "反空军")

# 含以下且不含四类对抗关键词时，保留官网原文（特殊攻击 / 功能性）
SPECIAL_KEEP_MARKERS = (
    "渗透",
    "维修",
    "占领",
    "采集",
    "建造",
    "阻挡敌军",
    "运输",
    "支援",
    "干扰",
    "心灵控制",
    "心灵支配",
    "基因突变",
    "抹除",
    "绑架",
    "囚禁",
    "放置炸弹",
    "窃取",
    "隐形发",
    "瘫痪",
    "弱化建筑",
    "自杀",
    "钻地运输",
    "区域控制",
    "冷冻支援",
    "步兵支援",
    "战场支援",
    "战地生产",
    "快速袭击",
    "近距离战斗",
    "迷雾",
    "发电机",
    "经济",
    "克隆",
    "防护罩",
    "铁幕",
    "无敌",
    "闪电风暴",
    "战术核弹",
    "超时空传送",
    "顶点暴风",
    "爆裂屏障",
    "狂暴",
    "心灵支配",
    "呼叫",
    "资源收集",
    "延展超时空",
    "电磁脉冲控制",
    "生成铁幕",
    "派驻",
    "绑架单位",
    "绑架",
    "同归于尽",
    "标记目标",
    "扰乱单位",
    "范围武器干扰",
)

ANTI_HINT = (
    "反建筑",
    "反步兵",
    "反装甲",
    "反海军",
    "反坦克",
    "反载具",
    "对空",
    "防空",
    "攻城",
    "突击",
    "远程反",
    "海战",
    "轰炸",
    "精确打击",
    "精准打击",
    "游击",
    "伏击",
    "反潜",
    "两栖突击",
    "防御",
    "狙击",
    "肃清",
    "反地面",
    "重型防空",
    "防空",
    "多功能作战",
    "超远程",
    "快速突击",
    "近战",
)


def _has_anti_hint(role: str) -> bool:
    return any(h in role for h in ANTI_HINT)


def should_keep_role(role: str, unit: dict) -> bool:
    if not role or not role.strip():
        return True
    cat = unit.get("category", "")
    if cat in ("superweapon", "campaign"):
        return True
    if cat == "infiltrator" and unit.get("infiltratorKind") == "spy":
        return True
    if any(m in role for m in SPECIAL_KEEP_MARKERS) and not _has_anti_hint(role):
        return True
    # 纯 EMP / 纵火 等
    if role.strip() in ("EMP", "纵火", "轰炸") and cat in ("infantry", "vehicle", "hero"):
        if role == "轰炸":
            return False  # 基洛夫 -> 反建筑
        return True
    return False


def infer_role_tags(role: str, unit: dict) -> set[str]:
    r = role.replace(" ", "")
    tags: set[str] = set()
    cat = unit.get("category", "")
    subtype = unit.get("subtype", "")
    weapon = unit.get("weapon", "") or ""
    name = unit.get("name", "")

    if any(k in r for k in ("反建筑", "攻城", "爆破", "轰炸")):
        tags.add("反建筑")
    if "纵火" in r:
        tags.add("反建筑")
    if any(k in r for k in ("反步兵", "反人员", "步兵集群", "肃清驻军", "肃清", "集群")):
        tags.add("反步兵")
    if "狙击" in r and "反步兵" not in r:
        tags.add("反步兵")
    if any(
        k in r
        for k in (
            "反装甲",
            "反坦克",
            "反载具",
            "反海军",
            "远程反装甲",
            "海战",
            "两栖突击",
            "反潜",
            "装甲",
        )
    ):
        tags.add("反装甲")
    if any(k in r for k in ("对空", "防空", "反空军")):
        tags.add("反空军")

    if "突击" in r:
        tags.add("反装甲")
        if "对空" in r:
            tags.add("反空军")
    if "精确打击" in r or "精准打击" in r:
        if subtype == "air" or "战机" in name or "轰炸" in name:
            tags.add("反装甲")
        else:
            tags.add("反装甲")
    if "游击" in r and "对空" in r:
        tags.add("反装甲")
        tags.add("反空军")
    elif "游击" in r:
        tags.add("反装甲")
    if "伏击" in r and "地雷" not in name:
        tags.add("反装甲")
    if "重火力" in r:
        tags.add("反建筑")
        tags.add("反装甲")
    if "多功能" in r and "作战" in r:
        tags.update({"反步兵", "反装甲", "反空军"})
    if "海战爆破" in r:
        tags.add("反装甲")
    if r in ("伏击",) or r.endswith("伏击"):
        tags.add("反装甲")
    if "远程防御" in r or "先进防御" in r:
        w = weapon
        if any(k in w for k in ("机枪", "机炮", "加特林", "步兵")):
            tags.add("反步兵")
        if any(k in w for k in ("导弹", "防空", "高射", "火箭", "金箭")) or "对空" in r:
            tags.add("反空军")
        if any(k in w for k in ("加农", "光棱", "磁暴", "炮", "弩", "离子", "中子")):
            tags.add("反装甲")
        if not tags:
            tags.add("反装甲")
    if "先进隐形防御" in r or ("隐形防御" in r and cat == "defense"):
        tags.add("反装甲")
    if "反地面" in r or "快速突击" in r or "重型突击" in r:
        tags.add("反装甲")
    if "重型防空" in r or r == "防空" or "防空" in r:
        tags.add("反空军")
    if "多功能作战" in r:
        tags.update({"反步兵", "反装甲", "反空军"})
    if "超远程打击" in r or ("攻城" in r and "EMP" not in r):
        tags.add("反建筑")
        if "反地面" in r or "攻城" in r:
            tags.add("反装甲")
    if r == "近战" or "近距离战斗" in r:
        tags.add("反步兵")
    if "超时空突击" in r:
        tags.add("反装甲")

    if "防御" in r or "阻拦" in r:
        if "反步兵" in r or "机枪" in weapon or "步兵" in r:
            tags.add("反步兵")
        if "对空" in r or "防空" in r:
            tags.add("反空军")
        if "反装甲" in r:
            tags.add("反装甲")

    if "放置炸弹" in r:
        tags.add("反建筑")
    if "快速袭击" in r and unit.get("category") == "hero":
        tags.add("反步兵")

    return tags


def normalize_role(unit: dict) -> str:
    role = (unit.get("role") or "").strip()
    if should_keep_role(role, unit):
        return role
    tags = infer_role_tags(role, unit)
    if not tags:
        return role
    return "、".join(t for t in ORDER if t in tags)


def apply_role_normalization(units: list[dict]) -> int:
    n = 0
    for u in units:
        old = u.get("role", "")
        new = normalize_role(u)
        if new != old:
            u["role"] = new
            n += 1
    return n


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    changed = apply_role_normalization(data["units"])
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated role on {changed} units in {OUT}")


if __name__ == "__main__":
    main()