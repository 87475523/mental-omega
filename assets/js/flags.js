/** 四大阵营通用徽标（无子阵营单位 / 同盟国联军） */
const FACTION_LOGO_FILE = {
  allied: "logo_allied.png",
  soviet: "logo_soviet.png",
  epsilon: "logo_epsilon.png",
  foehn: "logo_foehn.png",
};

/** 12 子阵营旗面（用户提供 logo_* 素材） */
const SUBFACTION_LOGO_FILE = {
  美利坚合众国: "logo_allied_usa.png",
  欧洲联盟: "logo_allied_ea.png",
  太平洋阵线: "logo_allied_pf.png",
  苏维埃俄罗斯: "logo_soviet_r.png",
  拉丁同盟: "logo_soviet_lc.png",
  中国: "logo_soviet_c.png",
  心灵军团: "logo_epsilon_pc.png",
  天蝎组织: "logo_epsilon_sc.png",
  总部守卫: "logo_epsilon_hq.png",
  狂鲨先锋: "logo_foehn_hh.png",
  科洛尼亚侧翼: "logo_foehn_wc.png",
  最后堡垒: "logo_foehn_lb.png",
};

const FACTION_LOGO_BASE = "assets/img/factions/";
const SUBFACTION_LOGO_BASE = "assets/img/subfactions/";

/** 顶栏同款官方标识，用于中立建筑背景与图标 */
export const MO_OFFICIAL_LOGO = "assets/img/mo3logo.png";

/** 侧栏对照表：四大阵营 + 十三子阵营（含同盟国联军）及缩写 */
export const FACTION_LEGEND = [
  {
    id: "allied",
    label: "盟军",
    abbr: "ALL",
    subs: [
      { name: "美利坚合众国", abbr: "USA" },
      { name: "欧洲联盟", abbr: "EA" },
      { name: "太平洋阵线", abbr: "PF" },
      { name: "同盟国联军", abbr: "CoA", useFactionLogo: true },
    ],
  },
  {
    id: "soviet",
    label: "苏联",
    abbr: "SOV",
    subs: [
      { name: "苏维埃俄罗斯", abbr: "RU" },
      { name: "拉丁同盟", abbr: "LC" },
      { name: "中国", abbr: "CN" },
    ],
  },
  {
    id: "epsilon",
    label: "厄普西隆",
    abbr: "EPS",
    subs: [
      { name: "心灵军团", abbr: "PC" },
      { name: "天蝎组织", abbr: "SC" },
      { name: "总部守卫", abbr: "HQ" },
    ],
  },
  {
    id: "foehn",
    label: "焚风",
    abbr: "FHN",
    subs: [
      { name: "狂鲨先锋", abbr: "HH" },
      { name: "科洛尼亚侧翼", abbr: "WC" },
      { name: "最后堡垒", abbr: "LB" },
    ],
  },
];

export function legendFactionLogoUrl(factionId) {
  const file = FACTION_LOGO_FILE[factionId];
  return file ? `${FACTION_LOGO_BASE}${file}` : null;
}

export function legendSubBannerUrl(subName, factionId) {
  const banner = SUBFACTION_LOGO_FILE[subName];
  if (banner) return `${SUBFACTION_LOGO_BASE}${banner}`;
  return legendFactionLogoUrl(factionId);
}

export function factionBackgroundUrl(factionId) {
  const file = FACTION_LOGO_FILE[factionId];
  return file ? `${FACTION_LOGO_BASE}${file}` : null;
}

/** 使用大阵营 3D 徽标（需 screen 混合） */
export function unitUsesFactionLogo(unit) {
  if (unit?.subfaction) return false;
  const fac = unit?.faction;
  return Boolean(fac && FACTION_LOGO_FILE[fac]);
}

export function unitUsesSubfactionBanner(unit) {
  const sub = unit?.subfaction;
  return Boolean(sub && SUBFACTION_LOGO_FILE[sub]);
}

export function isNeutralBuilding(unit) {
  return unit?.faction === "neutral" && unit?.catalogKind === "building";
}

export function unitUsesMoOfficialLogo(unit) {
  return isNeutralBuilding(unit);
}

export function unitFlagUrl(unit) {
  const sub = unit?.subfaction;
  if (sub && SUBFACTION_LOGO_FILE[sub]) {
    return `${SUBFACTION_LOGO_BASE}${SUBFACTION_LOGO_FILE[sub]}`;
  }
  const fac = unit?.faction || "neutral";
  if (fac === "neutral" && isNeutralBuilding(unit)) {
    return MO_OFFICIAL_LOGO;
  }
  const logo = FACTION_LOGO_FILE[fac];
  if (logo) {
    return `${FACTION_LOGO_BASE}${logo}`;
  }
  return MO_OFFICIAL_LOGO;
}
