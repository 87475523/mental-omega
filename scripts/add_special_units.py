#!/usr/bin/env python3
"""向 data/units.json 追加战役专属等特殊条目。"""
from __future__ import annotations

import json
import ssl
import urllib.request
from copy import deepcopy
from pathlib import Path

from classify_catalog import apply_catalog_to_units
from infer_tier import apply_tiers

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "units.json"
IMG_DIR = ROOT / "assets" / "img" / "units"

PARADOX_IMAGE = ROOT / "assets" / "img" / "units" / "paradox_engine.png"
PARADOX_IMAGE_URLS = [
    "https://media.moddb.com/images/mods/1/5/4016/f_paradox.png",
]

# 战役单位：subfaction 留空 = 图鉴「大阵营通用」；tierBand 由 infer_tier 标为 campaign（筛选「战役」）
CAMPAIGN_UNITS: list[dict] = [
    {
        "id": "allied-悖论引擎",
        "name": "悖论引擎",
        "faction": "allied",
        "factionZh": "盟军",
        "category": "campaign",
        "subtype": "air",
        "subfaction": None,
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
        ],
        "description": (
            "悖论引擎是心灵终结第二幕中同盟国联军的空中移动总部与王牌，由命运科技（SteinsTech）与金川工业联合打造的「悖论计划」"
            "产物。这艘巨型空中战舰装备六座光棱折射器与美杜莎导弹巢，可对地面与空中目标作战；其核心能力「时间静止」能让敌军陷入时间停滞，"
            "为盟军创造决定性的进攻窗口。在南极决战剧情中，悖论引擎对心灵终结仪发动最终冲击，成为整个盟军战役线的象征性史诗单位。"
        ),
        "source": "moapyr.miraheze.org",
        "_image": "paradox",
    },
    {
        "id": "epsilon-冥府守护神",
        "name": "冥府守护者",
        "faction": "epsilon",
        "factionZh": "厄普西隆",
        "category": "campaign",
        "subtype": "vehicle",
        "subfaction": None,
        "cost": "4000",
        "speed": "3",
        "power": "",
        "hp": "2400",
        "armor": "重甲",
        "prerequisite": "战役专属（厄普西隆南极核心防线）",
        "role": "高级防御车辆",
        "weapon": "强力溶解射线",
        "range": "20（最小射程8）",
        "traits": [
            "战役专属史诗单位（第二幕南极决战）",
            "对地 / 对空，带范围伤害",
            "自动回复耐久度",
            "免疫超时空武器与绑架、免疫反转武器",
            "EMP 持续时间减少 75%",
            "高级碾压",
        ],
        "description": (
            "冥府守护神（Ganzir Defender，亦常被称作冥府守护者）是厄普西隆总部守卫为南极核心基地与心灵终结仪打造的巨型移动火炮。"
            "于任务「逆流而上」「通天之塔」等地登场，常与心灵能量源屏障配合构成防线。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "epsilon-巨像",
    },
    {
        "id": "allied-新型长剑毁灭装甲",
        "name": "新型长剑毁灭装甲",
        "faction": "allied",
        "factionZh": "盟军",
        "category": "campaign",
        "subtype": "vehicle",
        "subfaction": None,
        "cost": "2500",
        "speed": "6",
        "power": "",
        "hp": "2500",
        "armor": "重甲",
        "prerequisite": "战役专属（特殊行动「数码守护神」）",
        "role": "战地镇压",
        "weapon": "155mm主炮（×2）/导弹（×2）/逆温炮（×2）/HK5 UMP冲锋枪 / 反转力场",
        "range": "6.5–11.5（因武器而异）",
        "traits": [
            "战役专属史诗单位",
            "逆温炮减速步兵与 terror drone；反转力场将部分伤害转为治疗",
            "载员武器：冲锋枪与反转力场",
            "侦测隐形与潜水（范围7）",
            "自动驾驶，免疫心灵控制",
        ],
        "description": (
            "太平洋阵线曾短暂研发的 epic 步行机甲，在特殊行动「数码守护神」中遭叛军窃取并改装。"
            "其武装与长剑步兵装甲同源但火力与防护全面升级，是高压推进战中的精英镇压平台。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "allied-长剑步兵装甲",
    },
    {
        "id": "soviet-基洛夫指挥艇",
        "name": "基洛夫指挥艇",
        "faction": "soviet",
        "factionZh": "苏联",
        "category": "campaign",
        "subtype": "air",
        "subfaction": None,
        "cost": "—",
        "speed": "8（飞行）",
        "power": "",
        "hp": "3000",
        "armor": "中型飞行器",
        "prerequisite": "战役专属（苏联第二幕「醒醒脑」撤离载具）",
        "role": "撤离运输 / 轰炸",
        "weapon": "FAB-1500 炸弹",
        "range": "—",
        "traits": [
            "战役专属单位",
            "苏联将军撤离莫斯科时的关键空中载具",
            "挑战「革命思想」中亦出现核武旗舰型基洛夫",
        ],
        "description": (
            "基洛夫指挥艇（Kirov Command Airship）是标准基洛夫飞艇的战役改型，在苏联第二幕任务「醒醒脑」中护送将军撤离。"
            "体型与火力均针对长途突围与压制沿途防空而配置。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "soviet-基洛夫飞艇",
    },
    {
        "id": "epsilon-死神之手",
        "name": "死神之手",
        "faction": "epsilon",
        "factionZh": "厄普西隆",
        "category": "campaign",
        "subtype": "air",
        "subfaction": None,
        "cost": "—",
        "speed": "8–9（飞行，左右手）",
        "power": "",
        "hp": "3000",
        "armor": "重甲飞行器",
        "prerequisite": "战役专属（苏联12「死神之手」）",
        "role": "无敌防御飞行器（成对）",
        "weapon": "超能磁爆线圈 / 心灵电击链",
        "range": "15",
        "traits": [
            "战役专属史诗单位（即埃列什基伽勒之手，左右各一）",
            "超能护盾下几乎不可摧毁，击杀尤里后失效",
            "可渗透超能转换器暂时瘫痪武器",
            "攻击可连锁额外目标",
        ],
        "description": (
            "「死神之手」是苏军最终任务中对一对巨型飞行器的通称，正式名称为埃列什基伽勒之手（Hands of Ereshkigal）。"
            "心灵军团以它们保卫莫斯科克里姆林宫，直至尤里被击毙。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "epsilon-空中要塞伊利卡拉",
    },
    {
        "id": "soviet-超级天启坦克",
        "name": "超级天启坦克",
        "faction": "soviet",
        "factionZh": "苏联",
        "category": "campaign",
        "subtype": "vehicle",
        "subfaction": None,
        "cost": "5000",
        "speed": "5–6",
        "power": "",
        "hp": "7500–60000",
        "armor": "重甲",
        "prerequisite": "战役 / 挑战（如「疯狂巨兽」「坦克大战」）",
        "role": "强化主战坦克",
        "weapon": "125mm磁能增幅加农炮（×2）/「猛犸牙」导弹或火箭（×4）",
        "range": "8–9",
        "traits": [
            "战役专属（及挑战可造）",
            "极高耐久，无人驾驶的机器人坦克",
            "免疫心灵控制、寄生与碾压",
            "定期治疗光环（步兵）",
            "挑战「坦克大战」限造一辆",
        ],
        "description": (
            "苏维埃俄罗斯对天启坦克的极限强化型，在盟军合作任务「疯狂巨兽」中遭黑客夺取并反攻苏军，"
            "亦在挑战「坦克大战」周期性围攻玩家。耐久与抗性远超量产天启，是名副其实的不动巨兽。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "stolen-soviet-天启坦克",
    },
    {
        "id": "allied-超级雷神炮艇",
        "name": "超级雷神炮艇",
        "faction": "allied",
        "factionZh": "盟军",
        "category": "campaign",
        "subtype": "air",
        "subfaction": None,
        "cost": "2000",
        "speed": "15（飞行）",
        "power": "",
        "hp": "1200",
        "armor": "重型飞行器",
        "prerequisite": "战役专属（苏联合作「雷霆之神」）",
        "role": "区域控制",
        "weapon": "「雷神之锤」引雷无人机 / 导弹 / 折射棱镜 / 360mm舰炮",
        "range": "7–16（因武器而异）",
        "traits": [
            "战役专属史诗单位",
            "欧洲联盟雷神炮艇的全面增强版",
            "自动回复耐久度",
        ],
        "description": (
            "欧洲联盟实验阶段的旗舰级雷神改型，原型工厂遭苏军摧毁而未能量产。"
            "在合作任务「雷霆之神」中作为核心打击目标出现，火力配置远超常规雷神炮艇。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "allied-雷神炮艇",
    },
    {
        "id": "soviet-黑色百夫长",
        "name": "黑色百夫长",
        "faction": "soviet",
        "factionZh": "苏联",
        "category": "campaign",
        "subtype": "vehicle",
        "subfaction": None,
        "cost": "—",
        "speed": "4",
        "power": "",
        "hp": "5500",
        "armor": "重甲",
        "prerequisite": "战役专属（苏军第二幕后期决战支援）",
        "role": "攻城机甲",
        "weapon": "420mm主炮 / 导弹发射器",
        "range": "18+",
        "traits": [
            "战役专属史诗单位",
            "基于百夫长攻城机甲的战役强化 / 特涂变体",
            "常通过空降舱或战场增援投入（如「死神之手」等）",
            "步兵可在舱内对外射击",
        ],
        "description": (
            "黑色百夫长是百夫长攻城机甲在战役中的特化形象，采用深色涂装并常在苏军第二幕高潮任务中作为友军史诗增援登场，"
            "承担与标准百夫长类似的远程拆家与反空军职责，但无法在正常遭遇战中生产。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "soviet-百夫长攻城机甲",
    },
    {
        "id": "soviet-佩龙旗舰",
        "name": "佩龙旗舰",
        "faction": "soviet",
        "factionZh": "苏联",
        "category": "campaign",
        "subtype": "air",
        "subfaction": None,
        "cost": "—",
        "speed": "16（飞行）",
        "power": "",
        "hp": "3500–5000",
        "armor": "重型飞行器",
        "prerequisite": "战役专属（苏联12「死神之手」）",
        "role": "区域控制 / 磁能火力支援",
        "weapon": "连锁磁能炮",
        "range": "10",
        "traits": [
            "战役专属史诗单位",
            "为范围内磁能武器提供火力加成（类似磁能过载）",
            "连锁磁能炮附带 EMP",
            "免疫心灵控制，自动回复耐久",
        ],
        "description": (
            "本为苏维埃俄罗斯研发的史诗飞行器，心灵军团占领莫斯科后将其投入守城。"
            "在任务「死神之手」中自苏维埃宫废墟起飞，巡逻克里姆林宫上空；占领雷达站后可短暂为苏军所用。"
        ),
        "source": "moapyr.miraheze.org",
        "_fallback_image_id": "soviet-磁能巡航坦克",
    },
]

CAMPAIGN_IDS = {u["id"] for u in CAMPAIGN_UNITS}


def download_paradox_image() -> str:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()
    headers = {"User-Agent": "MentalOmegaCodex/1.0"}
    for url in PARADOX_IMAGE_URLS:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
                data = resp.read()
                if len(data) < 1000 or b"html" in data[:200].lower():
                    continue
                PARADOX_IMAGE.write_bytes(data)
                return "assets/img/units/paradox_engine.png"
        except OSError:
            continue
    return ""


def _copy_images(entry: dict, units_by_id: dict[str, dict]) -> None:
    key = entry.pop("_fallback_image_id", None)
    if key and key in units_by_id:
        base = units_by_id[key]
        for field in ("image", "imageCameo", "imageRemote", "imageCameoRemote"):
            if base.get(field):
                entry[field] = base[field]
    if entry.get("_image") == "paradox":
        entry.pop("_image", None)
        remote = PARADOX_IMAGE_URLS[0]
        entry["imageRemote"] = remote
        entry["imageCameoRemote"] = remote
        local = download_paradox_image()
        if local:
            entry["image"] = local
            entry["imageCameo"] = local
        else:
            entry["image"] = remote
            entry["imageCameo"] = remote
    else:
        entry.pop("_image", None)
    for field in ("image", "imageCameo", "imageRemote", "imageCameoRemote"):
        entry.setdefault(field, "")


def build_campaign_entries(units_by_id: dict[str, dict]) -> list[dict]:
    built: list[dict] = []
    for template in CAMPAIGN_UNITS:
        entry = deepcopy(template)
        _copy_images(entry, units_by_id)
        built.append(entry)
    return built


def merge_special_units(units: list[dict]) -> None:
    units_by_id = {u["id"]: u for u in units}
    units[:] = [u for u in units if u.get("id") not in CAMPAIGN_IDS]
    units.extend(build_campaign_entries(units_by_id))
    apply_catalog_to_units(units)
    apply_tiers(units)


def main() -> None:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    merge_special_units(data["units"])
    data["count"] = len(data["units"])
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Campaign units: {len(CAMPAIGN_UNITS)} (total {data['count']})")


if __name__ == "__main__":
    main()