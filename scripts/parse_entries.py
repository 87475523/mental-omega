"""解析官网文本中的单位 / 防御建筑条目。"""
from __future__ import annotations

import re

STAT_KEYS = {
    "价格": "cost",
    "速度": "speed",
    "电力": "power",
    "耐久度": "hp",
    "护甲类型": "armor",
    "训练前提": "prerequisite",
    "生产前提": "prerequisite",
    "建造前提": "prerequisite",
    "使用前提": "prerequisite",
    "作用": "role",
    "武器": "weapon",
    "装备": "weapon",
    "射程": "range",
    "攻击距离": "range",
    "侦测范围": "sight",
    "生产地点": "prerequisite",
}

SKIP_LINE = re.compile(
    r"^(Mental Omega|命令与征服|Page image:|http://|https://|"
    r".*心灵终结.*几乎完美|中立科技建筑|厄普西隆步兵\s*$|"
    r".*英雄\s*$|附加信息|.*建筑\s*$|.*步兵\s*$|.*单位\s*$)"
)

SUBFACTION_PATTERNS = [
    re.compile(r"这是\s*(.+?)的专属"),
    re.compile(r"这位突击队员为\s*(.+?)效力"),
    re.compile(r"这个突击队员为\s*(.+?)效力"),
]

SUBFACTION_ALIASES = {
    "厄普西隆总部守卫": "总部守卫",
}


def normalize_subfaction(name: str | None) -> str | None:
    if not name:
        return None
    return SUBFACTION_ALIASES.get(name.strip(), name.strip())

TECH_DEFENSE_PREFIXES = (
    "科技重机枪塔",
    "科技炮台",
    "科技防空导弹",
    "科技加农炮阵地",
    "科技重炮阵地",
    "科技防空阵地",
    "科技保护伞",
    "科技混凝土碉堡",
    "科技混凝土要塞",
)


def _has_stats_following(lines: list[str], idx: int) -> bool:
    j = idx + 1
    while j < len(lines) and not lines[j].strip():
        j += 1
    if j >= len(lines):
        return False
    st = lines[j].strip()
    return st.startswith(("- 价格", "- 电力", "- 耐久度"))


def _is_title_line(line: str, idx: int, lines: list[str], *, combat_only_price: bool) -> bool:
    s = line.strip()
    if not s or s.startswith("-") or SKIP_LINE.match(s):
        return False
    if s.startswith(("这是", "这位", "这个", "支援技能")):
        return False
    if "版权" in s or "注册商标" in s:
        return False
    if re.match(r"^[A-Za-z].*\.(jpg|png|gif)", s):
        return False
    if not _has_stats_following(lines, idx):
        return False
    if combat_only_price:
        j = idx + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        return lines[j].strip().startswith("- 价格")
    return True


def is_tech_defense_building(unit: dict) -> bool:
    name = unit.get("name", "")
    if name.startswith(TECH_DEFENSE_PREFIXES):
        return True
    armor = unit.get("armor", "")
    return "防御建筑" in armor or "大型防御建筑" in armor


def is_infiltrator_unit(unit: dict) -> bool:
    """可渗透敌方建筑、具备官网标准渗透效果列表的步兵。"""
    traits = unit.get("traits") or []
    return any("敌军雷达：重置被渗透方的黑幕" in t for t in traits)


def is_superweapon_building(unit: dict) -> bool:
    traits = unit.get("traits") or []
    return any(
        "重置其超级武器的冷却时间" in t or "重置被渗透超级武器的冷却时间" in t for t in traits
    )


SUPERWEAPON_SKILL_TITLE = re.compile(r"^(?:支援|攻击)型超级武器")

BUILDER_FACTION_ZH = {
    "盟军": ("allied", "盟军"),
    "苏联": ("soviet", "苏联"),
    "厄普西隆": ("epsilon", "厄普西隆"),
    "焚风": ("foehn", "焚风"),
}
STOLEN_BUILDER_RE = re.compile(r"^(盟军|苏联|厄普西隆|焚风)")
STOLEN_TARGET_RE = re.compile(r"（渗透(盟军|苏联|厄普西隆|焚风)得到）")
STOLEN_UNLOCK_RE = re.compile(r"该单位需要通过渗透(.+?)得到")


def is_stolen_infiltrator_unit(unit: dict) -> bool:
    desc = unit.get("description") or ""
    return "需要通过渗透" in desc


def apply_stolen_infiltrator_meta(unit: dict) -> None:
    """渗透科技单位：阵营为可建造方（描述前缀），非被渗透方。"""
    desc = unit.get("description") or ""
    unit["category"] = "infiltrator"
    unit["infiltratorKind"] = "stolen"
    m_builder = STOLEN_BUILDER_RE.match(desc)
    if m_builder:
        unit["faction"], unit["factionZh"] = BUILDER_FACTION_ZH[m_builder.group(1)]
    else:
        pre = unit.get("prerequisite") or ""
        for zh, pair in BUILDER_FACTION_ZH.items():
            if pre.startswith(zh):
                unit["faction"], unit["factionZh"] = pair
                break
    m_target = STOLEN_TARGET_RE.search(desc)
    if m_target:
        unit["infiltratorTarget"] = m_target.group(1)
    m = STOLEN_UNLOCK_RE.search(desc)
    if m:
        unit["infiltratorUnlock"] = m.group(1).strip()


def parse_entries(
    text: str,
    faction: str,
    faction_zh: str,
    *,
    entry_kind: str,
    section: str = "all",
) -> list[dict]:
    """
    section:
      - all: 战斗单位页（步兵/载具）
      - defense: 仅「XX防御建筑」小节之后
      - tech_defense: 中立页中的科技防御炮台
      - superweapon: 各阵营建筑页中、防御小节之前的超级武器建筑
      - structure: 各阵营建筑页中、防御小节之前的常规建筑（不含超级武器）
      - tech_structures: 中立科技建筑页（含可占领建筑，不含已单独收录的科技防御）
      - stolen_tech: 渗透科技单位专页（page=stolen_tech）
    """
    lines = text.split("\n")
    units: list[dict] = []
    i = 0
    in_hero = False
    in_defense_section = section == "tech_defense"
    pending_subfaction: str | None = None
    combat = entry_kind not in ("defense", "superweapon", "stolen_tech", "building")
    in_structure_section = section == "tech_structures"

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if section == "structure" and re.search(r"建筑\s*$", stripped) and "防御" not in stripped:
            if len(stripped) < 24:
                in_structure_section = True
                i += 1
                continue
        if section == "tech_structures" and "中立科技建筑" in stripped:
            in_structure_section = True
            i += 1
            continue
        if section in ("defense", "superweapon", "structure") and re.search(
            r"防御建筑\s*$", stripped
        ):
            in_defense_section = True
            i += 1
            continue
        if section == "defense" and not in_defense_section:
            i += 1
            continue
        if section in ("superweapon", "structure") and in_defense_section:
            i += 1
            continue
        if section == "structure" and not in_structure_section:
            i += 1
            continue

        if re.search(r"英雄\s*$", stripped) and len(stripped) < 20:
            in_hero = True
            i += 1
            continue

        for pat in SUBFACTION_PATTERNS:
            m = pat.search(stripped)
            if m:
                pending_subfaction = normalize_subfaction(m.group(1))
                break

        if SUPERWEAPON_SKILL_TITLE.match(stripped):
            i += 1
            continue

        if not _is_title_line(line, i, lines, combat_only_price=combat):
            i += 1
            continue

        name = stripped
        stats: dict[str, str] = {}
        traits: list[str] = []
        description_parts: list[str] = []
        subfaction = pending_subfaction
        pending_subfaction = None
        i += 1

        while i < len(lines):
            ln = lines[i]
            st = ln.strip()
            if _is_title_line(ln, i, lines, combat_only_price=combat):
                break
            if st.startswith("- "):
                body = st[2:].strip()
                sep = "：" if "：" in body else (":" if ":" in body else None)
                if sep:
                    key, val = body.split(sep, 1)
                    key = key.strip()
                    if key in STAT_KEYS:
                        stats[STAT_KEYS[key]] = val.strip()
                    else:
                        traits.append(body)
                else:
                    traits.append(body)
            elif st in ("附加信息：", "附加信息"):
                i += 1
                while i < len(lines):
                    tln = lines[i].strip()
                    if _is_title_line(lines[i], i, lines, combat_only_price=combat):
                        break
                    if tln.startswith("- "):
                        traits.append(tln[2:].strip())
                    i += 1
                continue
            elif st:
                for pat in SUBFACTION_PATTERNS:
                    m = pat.search(st)
                    if m:
                        subfaction = normalize_subfaction(m.group(1))
                if "需要通过渗透" in st or re.search(r"渗透.+得到", st):
                    description_parts.insert(0, st)
                elif len(st) > 40:
                    description_parts.append(st)
            i += 1

        desc = re.sub(r"\s+", " ", " ".join(description_parts).strip())
        cost = stats.get("cost", "").lstrip("$").strip()
        if cost == "-":
            cost = ""

        if entry_kind == "defense":
            category = "defense"
            subtype = "defense"
        elif entry_kind == "superweapon":
            category = "superweapon"
            subtype = "superweapon"
        elif entry_kind == "building":
            category = "building"
            subtype = "building"
        else:
            category = "hero" if (in_hero or any("训练上限" in t for t in traits)) else entry_kind
            subtype = entry_kind

        unit = {
            "id": f"{faction}-{name}",
            "name": name,
            "faction": faction,
            "factionZh": faction_zh,
            "category": category,
            "subtype": subtype,
            "subfaction": normalize_subfaction(subfaction),
            "cost": cost,
            "speed": stats.get("speed", ""),
            "power": stats.get("power", ""),
            "hp": stats.get("hp", ""),
            "armor": stats.get("armor", ""),
            "prerequisite": stats.get("prerequisite", ""),
            "role": stats.get("role", ""),
            "weapon": stats.get("weapon", ""),
            "range": stats.get("range", ""),
            "traits": traits,
            "description": desc[:2000] if desc else "",
            "image": "",
            "imageCameo": "",
            "source": "mentalomega.com",
        }

        if section == "tech_defense" and not is_tech_defense_building(unit):
            continue
        if section == "superweapon" and not is_superweapon_building(unit):
            continue
        if section == "structure":
            if is_superweapon_building(unit):
                continue
            if is_tech_defense_building(unit):
                continue
        if section == "tech_structures":
            if is_tech_defense_building(unit):
                continue
        if section == "stolen_tech":
            if not is_stolen_infiltrator_unit(unit):
                continue
            apply_stolen_infiltrator_meta(unit)

        if is_infiltrator_unit(unit) and unit.get("category") not in ("hero",):
            unit["category"] = "infiltrator"
            unit["subtype"] = "infantry"
            unit["infiltratorKind"] = "spy"

        units.append(unit)

    return units