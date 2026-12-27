#!/usr/bin/env python3
"""从 mentalomega.com 中文版抓取单位数据并生成 JSON。"""
from __future__ import annotations

import json
import re
import ssl
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys

sys.path.insert(0, str(ROOT / "scripts"))
from infer_tier import apply_tiers  # noqa: E402
from parse_entries import is_infiltrator_unit, parse_entries  # noqa: E402
OUT = ROOT / "data" / "units.json"
IMG_DIR = ROOT / "assets" / "img" / "units"

PAGES = [
    ("allied", "infantry", "https://www.mentalomega.com/ch/index.php?page=allied_infantry"),
    ("allied", "vehicle", "https://www.mentalomega.com/ch/index.php?page=allied_units"),
    ("soviet", "infantry", "https://www.mentalomega.com/ch/index.php?page=soviet_infantry"),
    ("soviet", "vehicle", "https://www.mentalomega.com/ch/index.php?page=soviet_units"),
    ("epsilon", "infantry", "https://www.mentalomega.com/ch/index.php?page=epsilon_infantry"),
    ("epsilon", "vehicle", "https://www.mentalomega.com/ch/index.php?page=epsilon_units"),
    ("foehn", "infantry", "https://mentalomega.com/ch/index.php?page=foehn_infantry"),
    ("foehn", "vehicle", "https://mentalomega.com/ch/index.php?page=foehn_units"),
]

STRUCTURE_PAGES = [
    ("allied", "https://www.mentalomega.com/ch/index.php?page=allied_structures"),
    ("soviet", "https://www.mentalomega.com/ch/index.php?page=soviet_structures"),
    ("epsilon", "https://www.mentalomega.com/ch/index.php?page=epsilon_structures"),
    ("foehn", "https://mentalomega.com/ch/index.php?page=foehn_structures"),
    ("neutral", "https://www.mentalomega.com/ch/index.php?page=tech_structures"),
]

DEFENSE_PAGES = [
    ("allied", "https://www.mentalomega.com/ch/index.php?page=allied_structures", "defense"),
    ("soviet", "https://www.mentalomega.com/ch/index.php?page=soviet_structures", "defense"),
    ("epsilon", "https://www.mentalomega.com/ch/index.php?page=epsilon_structures", "defense"),
    ("foehn", "https://mentalomega.com/ch/index.php?page=foehn_structures", "defense"),
    ("neutral", "https://www.mentalomega.com/ch/index.php?page=tech_structures", "tech_defense"),
]

STOLEN_TECH_URL = "https://www.mentalomega.com/ch/index.php?page=stolen_tech"

SUPERWEAPON_PAGES = [
    ("allied", "https://www.mentalomega.com/ch/index.php?page=allied_structures"),
    ("soviet", "https://www.mentalomega.com/ch/index.php?page=soviet_structures"),
    ("epsilon", "https://www.mentalomega.com/ch/index.php?page=epsilon_structures"),
    ("foehn", "https://mentalomega.com/ch/index.php?page=foehn_structures"),
]

FACTION_ZH = {
    "allied": "盟军",
    "soviet": "苏联",
    "epsilon": "厄普西隆",
    "foehn": "焚风",
    "neutral": "中立",
}


def fetch(url: str) -> str:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "MentalOmegaCodex/1.0 (local fan tool)"},
    )
    with urllib.request.urlopen(req, timeout=60, context=ctx) as resp:
        return resp.read().decode("utf-8", errors="replace")


IMAGE_BASE = "https://www.mentalomega.com/ch/"
RENDER_HOST = "https://mentalomega.com/images/"

UNIT_BLOCK_RE = re.compile(
    r'<a name="[^"]*"></a><b>(.*?)</b>(.*?)(?=<a name="|\Z)',
    re.S | re.I,
)
RENDER_IMG_RE = re.compile(
    r'<img[^>]+src="([^"]*/images/(?:inf|units|bld)/[^"]+)"',
    re.I,
)
CAMEO_IMG_RE = re.compile(
    r'<img[^>]+src="([^"]*images/cameo/[^"]+)"',
    re.I,
)
TECH_TABLE_BLOCK_RE = re.compile(
    r"<tr><td[^>]*>\s*<span[^>]*><b>(.*?)</b></span></td></tr>\s*<tr><td[^>]*>(.*?)</td></tr>",
    re.S | re.I,
)


def normalize_image_url(src: str) -> str:
    src = src.strip().replace("&amp;", "&")
    if src.startswith("//"):
        src = "https:" + src
    src = re.sub(r"^http://", "https://", src, flags=re.I)
    if src.startswith("images/"):
        return IMAGE_BASE + src
    if "/images/" in src and not src.startswith("https://"):
        return RENDER_HOST + src.split("/images/", 1)[1]
    return src


def _images_from_html_block(body: str) -> dict[str, str]:
    render = ""
    cameo = ""
    m = RENDER_IMG_RE.search(body)
    if m:
        render = normalize_image_url(m.group(1))
    m = CAMEO_IMG_RE.search(body)
    if m:
        cameo = normalize_image_url(m.group(1))
    out: dict[str, str] = {}
    if render:
        out["render"] = render
    if cameo:
        out["cameo"] = cameo
    return out


def build_image_map(html: str) -> dict[str, dict[str, str]]:
    """单位中文名 -> { render, cameo }"""
    out: dict[str, dict[str, str]] = {}
    for raw_name, body in UNIT_BLOCK_RE.findall(html):
        name = re.sub(r"<[^>]+>", "", raw_name)
        name = re.sub(r"\s+", " ", name).strip()
        imgs = _images_from_html_block(body)
        if imgs:
            out[name] = imgs
    skip_titles = {"中立科技建筑"}
    for raw_name, body in TECH_TABLE_BLOCK_RE.findall(html):
        name = re.sub(r"<[^>]+>", "", raw_name)
        name = re.sub(r"\s+", " ", name).strip()
        if not name or name in skip_titles:
            continue
        imgs = _images_from_html_block(body)
        if imgs:
            prev = out.get(name, {})
            prev.update(imgs)
            out[name] = prev
    return out


def html_to_text(html: str) -> str:
    html = re.sub(r"<script[^>]*>[\s\S]*?</script>", "", html, flags=re.I)
    html = re.sub(r"<style[^>]*>[\s\S]*?</style>", "", html, flags=re.I)
    html = re.sub(r"<br\s*/?>", "\n", html, flags=re.I)
    html = re.sub(r"</p>", "\n", html, flags=re.I)
    html = re.sub(r"</h[1-6]>", "\n", html, flags=re.I)
    html = re.sub(r"</li>", "\n", html, flags=re.I)
    html = re.sub(r"<li[^>]*>", "\n- ", html, flags=re.I)
    text = re.sub(r"<[^>]+>", "", html)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    text = re.sub(r"\r\n?", "\n", text)
    return text


def infer_vehicle_subtype(name: str, stats: dict, *, prerequisite: str = "") -> str:
    speed = stats.get("speed", "") or ""
    pre = prerequisite or stats.get("prerequisite", "") or ""

    air_name_kw = ("炮艇机", "飞艇", "空中战舰", "轰炸机", "运输机", "飞行要塞")
    if any(k in name for k in air_name_kw):
        return "air"

    if any(k in speed for k in ("飞行", "喷气机", "直升机", "悬浮升空")):
        if not ("陆地" in speed and "海军船坞" in pre):
            return "air"

    if "海军船坞" in pre or "军事码头" in pre:
        if "炮艇机" not in name:
            return "naval"

    if "炮艇" in name and "炮艇机" not in name:
        return "naval"

    naval_kw = (
        "驱逐舰",
        "巡洋舰",
        "航空母舰",
        "战列舰",
        "护卫舰",
        "运输艇",
        "无畏舰",
        "快艇",
        "巡逻艇",
        "母舰",
        "乌贼",
        "防空舰",
        "海豚",
        "潜艇",
        "巨鲸",
    )
    if any(k in name for k in naval_kw):
        return "naval"
    air_kw = (
        "直升机",
        "战机",
        "轰炸机",
        "飞行",
        "攻击机",
        "无人机",
        "飞碟",
        "空中战舰",
        "蜂",
        "秃鹰",
        "鹞式",
        "黑鹰",
        "风暴",
        "战鹰",
        "梭鱼",
        "无齿翼龙",
        "入侵飞碟",
        "毒蜥",
        "雷鸟",
        "爆裂蜂",
        "扫荡者",
        "走鹃",
        "蜂鸟",
        "千里马",
        "冷冻",
        "旅行者",
        "摄魂师",
    )
    if any(k in name for k in air_kw):
        return "air"
    return "ground"


def infer_unit_subtype(unit: dict) -> str:
    """统一推断兵种 subtype，与前端「兵种」筛选一致。"""
    cat = unit.get("category", "")
    name = unit.get("name", "")
    speed = unit.get("speed", "") or ""

    if cat == "defense":
        return "defense"
    if cat in ("building", "superweapon"):
        return cat
    if cat == "campaign":
        return unit.get("subtype") or "air"
    if cat == "infantry":
        return "infantry"
    if cat == "infiltrator":
        if unit.get("infiltratorKind") == "spy":
            return "infantry"
        return infer_vehicle_subtype(name, {"speed": speed}, prerequisite=unit.get("prerequisite") or "")
    if cat == "hero":
        if any(k in speed for k in ("飞行", "喷气机", "直升机")):
            return "air"
        return "infantry"
    if cat == "vehicle":
        return infer_vehicle_subtype(name, {"speed": speed}, prerequisite=unit.get("prerequisite") or "")
    return unit.get("subtype") or "ground"


def apply_unit_subtypes(units: list[dict]) -> int:
    changed = 0
    for u in units:
        sub = infer_unit_subtype(u)
        if u.get("subtype") != sub:
            u["subtype"] = sub
            changed += 1
    return changed


def parse_combat_page(text: str, faction: str, kind: str) -> list[dict]:
    parsed = parse_entries(
        text,
        faction,
        FACTION_ZH[faction],
        entry_kind=kind,
        section="all",
    )
    for u in parsed:
        if is_infiltrator_unit(u):
            u["category"] = "infiltrator"
            u["subtype"] = "infantry"
            u["infiltratorKind"] = "spy"
        elif kind == "vehicle" and u.get("category") != "hero":
            u["subtype"] = infer_vehicle_subtype(
                u["name"],
                {"speed": u.get("speed", "")},
                prerequisite=u.get("prerequisite") or "",
            )
    return parsed


def parse_structure_page(text: str, faction: str) -> list[dict]:
    section = "tech_structures" if faction == "neutral" else "structure"
    return parse_entries(
        text,
        faction,
        FACTION_ZH[faction],
        entry_kind="building",
        section=section,
    )


def parse_defense_page(text: str, faction: str, section: str) -> list[dict]:
    return parse_entries(
        text,
        faction,
        FACTION_ZH[faction],
        entry_kind="defense",
        section=section,
    )


def parse_stolen_tech_page(text: str) -> list[dict]:
    parsed = parse_entries(
        text,
        "neutral",
        "中立",
        entry_kind="vehicle",
        section="stolen_tech",
    )
    for u in parsed:
        u["subtype"] = infer_vehicle_subtype(
            u["name"],
            {"speed": u.get("speed", "")},
            prerequisite=u.get("prerequisite") or "",
        )
        u["id"] = f"stolen-{u['faction']}-{u['name']}"
    return parsed


def parse_superweapon_page(text: str, faction: str) -> list[dict]:
    return parse_entries(
        text,
        faction,
        FACTION_ZH[faction],
        entry_kind="superweapon",
        section="superweapon",
    )


def attach_images(units: list[dict], image_map: dict[str, dict[str, str]]) -> None:
    for u in units:
        imgs = image_map.get(u["name"], {})
        render = imgs.get("render", "")
        cameo = imgs.get("cameo", "")
        u["image"] = render or cameo
        u["imageCameo"] = cameo or render
        u["imageRemote"] = u["image"]
        u["imageCameoRemote"] = u["imageCameo"]


def cache_image(url: str) -> str:
    if not url:
        return ""
    safe_name = url.split("?")[0].rsplit("/", 1)[-1]
    if not re.match(r"^[A-Za-z0-9_.-]+\.(png|gif|jpg)$", safe_name, re.I):
        return url
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    dest = IMG_DIR / safe_name
    if not dest.exists():
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "MentalOmegaCodex/1.0 (local fan tool)"},
        )
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=45, context=ctx) as resp:
            dest.write_bytes(resp.read())
    return f"assets/img/units/{safe_name}"


def localize_images(units: list[dict]) -> None:
    urls: set[str] = set()
    for u in units:
        for key in ("imageRemote", "image", "imageCameoRemote", "imageCameo"):
            val = u.get(key, "")
            if val and val.startswith("http"):
                urls.add(val)
    if urls:
        with ThreadPoolExecutor(max_workers=12) as pool:
            list(pool.map(cache_image, sorted(urls)))
    for u in units:
        u["image"] = cache_image(u.get("imageRemote") or u.get("image", ""))
        u["imageCameo"] = cache_image(u.get("imageCameoRemote") or u.get("imageCameo", ""))


def main() -> None:
    all_units: list[dict] = []
    seen: set[str] = set()
    for faction, kind, url in PAGES:
        print(f"Fetching {url}...")
        raw = fetch(url)
        images = build_image_map(raw)
        text = html_to_text(raw)
        parsed = parse_combat_page(text, faction, kind)
        attach_images(parsed, images)
        for u in parsed:
            if u["id"] in seen:
                u["id"] = f"{u['id']}-{len(seen)}"
            seen.add(u["id"])
            all_units.append(u)
        print(f"  -> {len(parsed)} units")

    for faction, url in STRUCTURE_PAGES:
        print(f"Fetching structures {url}...")
        raw = fetch(url)
        images = build_image_map(raw)
        text = html_to_text(raw)
        parsed = parse_structure_page(text, faction)
        attach_images(parsed, images)
        for u in parsed:
            if u["id"] in seen:
                u["id"] = f"{u['id']}-{len(seen)}"
            seen.add(u["id"])
            all_units.append(u)
        print(f"  -> {len(parsed)} buildings")

    for faction, url, section in DEFENSE_PAGES:
        print(f"Fetching defenses {url}...")
        raw = fetch(url)
        images = build_image_map(raw)
        text = html_to_text(raw)
        parsed = parse_defense_page(text, faction, section)
        attach_images(parsed, images)
        for u in parsed:
            if u["id"] in seen:
                u["id"] = f"{u['id']}-{len(seen)}"
            seen.add(u["id"])
            all_units.append(u)
        print(f"  -> {len(parsed)} defenses")

    for faction, url in SUPERWEAPON_PAGES:
        print(f"Fetching superweapons {url}...")
        raw = fetch(url)
        images = build_image_map(raw)
        text = html_to_text(raw)
        parsed = parse_superweapon_page(text, faction)
        attach_images(parsed, images)
        for u in parsed:
            if u["id"] in seen:
                u["id"] = f"{u['id']}-{len(seen)}"
            seen.add(u["id"])
            all_units.append(u)
        print(f"  -> {len(parsed)} superweapons")

    print(f"Fetching stolen tech {STOLEN_TECH_URL}...")
    raw = fetch(STOLEN_TECH_URL)
    images = build_image_map(raw)
    text = html_to_text(raw)
    parsed = parse_stolen_tech_page(text)
    attach_images(parsed, images)
    for u in parsed:
        if u["id"] in seen:
            u["id"] = f"{u['id']}-{len(seen)}"
        seen.add(u["id"])
        all_units.append(u)
    print(f"  -> {len(parsed)} stolen-tech infiltrators")

    print("Caching images locally...")
    localize_images(all_units)
    apply_unit_subtypes(all_units)
    from classify_catalog import apply_catalog_to_units  # noqa: WPS433

    apply_catalog_to_units(all_units)
    apply_tiers(all_units)

    import add_special_units as special  # noqa: WPS433
    from normalize_roles import apply_role_normalization  # noqa: WPS433

    special.merge_special_units(all_units)
    apply_role_normalization(all_units)

    meta = {
        "version": "3.3.6.1.1",
        "title": "心灵终结单位图鉴",
        "source": "https://mentalomega.com/ch/",
        "fetchedAt": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
        "count": len(all_units),
        "units": all_units,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(all_units)} units to {OUT}")


if __name__ == "__main__":
    main()