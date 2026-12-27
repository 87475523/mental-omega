import { initBgm } from "./bgm.js";
import {
  FACTION_LEGEND,
  factionBackgroundUrl,
  legendFactionLogoUrl,
  legendSubBannerUrl,
  unitFlagUrl,
  unitUsesFactionLogo,
  unitUsesMoOfficialLogo,
  unitUsesSubfactionBanner,
} from "./flags.js";

const FACTION_COLORS = {
  allied: "var(--allied)",
  soviet: "var(--soviet)",
  epsilon: "var(--epsilon)",
  foehn: "var(--foehn)",
  neutral: "#94a3b8",
};

const KIND_LABELS = {
  all: "全部",
  building: "建筑",
  combat: "作战单位",
};

const BUILDING_TYPE_LABELS = {
  all: "全部",
  production: "生产建筑",
  tech: "科技建筑",
  power: "电力建筑",
  resource: "资源建筑",
  defense: "防御建筑",
  superweapon: "超级武器",
};

const COMBAT_BRANCH_LABELS = {
  all: "全部",
  army: "陆军",
  air: "空军",
  navy: "海军",
};

const COMBAT_ROLE_LABELS = {
  all: "全部",
  infantry: "步兵",
  armor: "装甲",
  hero: "英雄",
};

const COMBAT_ROLE_SECTION_TITLE = {
  army: "陆军分类",
  air: "空军分类",
  navy: "海军分类",
};

const TIER_LABELS = {
  all: "全部",
  1: "T1",
  2: "T2",
  3: "T3",
  infiltrator: "T4",
  behemoth: "巨兽",
  campaign: "战役",
};

const TIER_FILTER_ORDER = ["all", "1", "2", "3", "infiltrator", "behemoth", "campaign"];

const TIER_BAND_DISPLAY = {
  1: "T1",
  2: "T2",
  3: "T3",
  infiltrator: "T4",
  behemoth: "巨兽",
  campaign: "战役",
};

/** 子阵营展示顺序（其余名称按数据中出现顺序追加） */
const SUBFACTION_ORDER = {
  allied: ["美利坚合众国", "欧洲联盟", "太平洋阵线"],
  soviet: ["苏维埃俄罗斯", "拉丁同盟", "中国"],
  epsilon: ["心灵军团", "天蝎组织", "总部守卫"],
  foehn: ["狂鲨先锋", "科洛尼亚侧翼", "最后堡垒"],
};

const SUBFACTION_PARENT = {
  allied: "盟军",
  soviet: "苏联",
  epsilon: "厄普西隆",
  foehn: "焚风",
};

const SUBFACTION_FILTERABLE = new Set(Object.keys(SUBFACTION_ORDER));

const STAT_LABELS = [
  ["cost", "造价", (v) => (v ? `$${v}` : "—")],
  ["hp", "耐久", (v) => v || "—"],
  ["speed", "速度", (v) => v || "—"],
  ["armor", "护甲", (v) => v || "—"],
  ["prerequisite", "前提", (v) => v || "—"],
  ["role", "作用", (v) => v || "—"],
  ["weapon", "武器", (v) => v || "—"],
  ["range", "射程", (v) => v || "—"],
];

const state = {
  units: [],
  meta: {},
  search: "",
  faction: "all",
  subfaction: "all",
  kind: "all",
  buildingType: "all",
  combatBranch: "all",
  combatRole: "all",
  tier: "all",
  sort: "name",
};

const $ = (sel) => document.querySelector(sel);

function catalogDisplayLabel(unit) {
  if (unit.catalogKind === "building") {
    return BUILDING_TYPE_LABELS[unit.buildingType] || "建筑";
  }
  if (unit.catalogKind === "combat") {
    const branch = COMBAT_BRANCH_LABELS[unit.combatBranch] || "";
    const role = COMBAT_ROLE_LABELS[unit.combatRole] || "";
    if (branch && role) return `${branch}·${role}`;
    return "作战单位";
  }
  if (unit.category === "defense" || unit.category === "superweapon") {
    return BUILDING_TYPE_LABELS[unit.category === "superweapon" ? "superweapon" : "defense"];
  }
  return "作战单位";
}

function renderChipGroup(container, entries, activeValue) {
  container.innerHTML = entries
    .map(([id, label]) => {
      const active = id === activeValue;
      return `<button type="button" class="chip${active ? " active" : ""}" data-value="${escapeHtml(
        id
      )}">${escapeHtml(label)}</button>`;
    })
    .join("");
}

function setSectionVisible(section, visible) {
  section.classList.toggle("hidden", !visible);
  section.setAttribute("aria-hidden", visible ? "false" : "true");
}

function updateCatalogFilterUI() {
  const buildingSec = $("#building-type-section");
  const combatBranchSec = $("#combat-branch-section");
  const combatRoleSec = $("#combat-role-section");

  if (state.kind === "building") {
    setSectionVisible(buildingSec, true);
    setSectionVisible(combatBranchSec, false);
    setSectionVisible(combatRoleSec, false);
    state.combatBranch = "all";
    state.combatRole = "all";
    renderChipGroup(
      $("#building-type-chips"),
      Object.entries(BUILDING_TYPE_LABELS),
      state.buildingType
    );
    return;
  }

  setSectionVisible(buildingSec, false);
  state.buildingType = "all";

  if (state.kind === "combat") {
    setSectionVisible(combatBranchSec, true);
    renderChipGroup(
      $("#combat-branch-chips"),
      Object.entries(COMBAT_BRANCH_LABELS),
      state.combatBranch
    );
    const showRole =
      state.combatBranch === "army" || state.combatBranch === "air" || state.combatBranch === "navy";
    setSectionVisible(combatRoleSec, showRole);
    if (!showRole) {
      state.combatRole = "all";
    } else {
      $("#combat-role-heading").textContent =
        COMBAT_ROLE_SECTION_TITLE[state.combatBranch] || "分类";
      renderChipGroup(
        $("#combat-role-chips"),
        Object.entries(COMBAT_ROLE_LABELS),
        state.combatRole
      );
    }
    return;
  }

  setSectionVisible(combatBranchSec, false);
  setSectionVisible(combatRoleSec, false);
  state.combatBranch = "all";
  state.combatRole = "all";
}

function statFields(unit) {
  if (unit.category === "campaign") {
    return [
      ["cost", "造价", (v) => (v ? `$${v}` : "—")],
      ["hp", "耐久", (v) => v || "—"],
      ["speed", "速度", (v) => v || "—"],
      ["armor", "护甲", (v) => v || "—"],
      ["prerequisite", "前提", (v) => v || "—"],
      ["role", "作用", (v) => v || "—"],
      ["weapon", "武器", (v) => v || "—"],
      ["range", "射程", (v) => v || "—"],
    ];
  }
  if (unit.category === "infiltrator") {
    const rows = [...STAT_LABELS];
    if (unit.infiltratorUnlock || unit.infiltratorTarget) {
      rows.splice(5, 0, [
        "infiltratorUnlock",
        "渗透解锁",
        (u) => {
          const need = u.infiltratorUnlock || "";
          const target = u.infiltratorTarget;
          if (target && need) return `渗透${target}：${need}`;
          if (target) return `渗透${target}`;
          return need || "—";
        },
      ]);
    }
    return rows;
  }
  if (unit.category === "defense" || unit.category === "superweapon" || unit.category === "building") {
    return [
      ["cost", "造价", (v) => (v ? `$${v}` : "—")],
      ["hp", "耐久", (v) => v || "—"],
      ["power", "电力", (v) => (v !== undefined && v !== "" ? v : "—")],
      ["armor", "护甲", (v) => v || "—"],
      ["prerequisite", "前提", (v) => v || "—"],
      ["role", "作用", (v) => v || "—"],
      ["weapon", "武器", (v) => v || "—"],
      ["range", "射程", (v) => v || "—"],
    ];
  }
  return STAT_LABELS;
}

function tierLabel(unit) {
  if (unit.tierBand && TIER_BAND_DISPLAY[unit.tierBand]) {
    return TIER_BAND_DISPLAY[unit.tierBand];
  }
  if (unit.tier == null || unit.tier === undefined) return null;
  return `T${unit.tier}`;
}

/** 阵营归类：大阵营通用 或 具体子阵营 */
function factionAffiliationLabel(unit) {
  if (unit.subfaction) return unit.subfaction;
  const zh = unit.factionZh || "";
  if (unit.faction === "neutral") return zh || "中立";
  return zh ? `${zh}通用` : "通用";
}

function subfactionsForFaction(factionId) {
  const order = SUBFACTION_ORDER[factionId] || [];
  const seen = new Set();
  const list = [];
  for (const name of order) {
    if (seen.has(name)) continue;
    const has = state.units.some((u) => u.faction === factionId && u.subfaction === name);
    if (has) {
      list.push(name);
      seen.add(name);
    }
  }
  for (const u of state.units) {
    if (u.faction !== factionId || !u.subfaction || seen.has(u.subfaction)) continue;
    list.push(u.subfaction);
    seen.add(u.subfaction);
  }
  return list;
}

function syncFactionFilterChips() {
  const facGroup = document.querySelector('[data-filter="faction"]');
  if (facGroup) {
    facGroup.querySelectorAll(".chip").forEach((c) => {
      c.classList.toggle("active", c.dataset.value === state.faction);
    });
  }
  updateSubfactionFilterUI();
  updateLegendActiveState();
}

function updateLegendActiveState() {
  const root = $("#faction-legend");
  if (!root) return;
  root.querySelectorAll("[data-legend-faction]").forEach((btn) => {
    const fac = btn.dataset.legendFaction;
    const sub = btn.dataset.legendSub || "";
    let on = false;
    if (sub) {
      on = state.faction === fac && state.subfaction === sub;
    } else {
      on = state.faction === fac && state.subfaction === "all";
    }
    btn.classList.toggle("is-active", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
  });
}

function renderFactionLegend() {
  const root = $("#faction-legend");
  if (!root) return;

  const blocks = FACTION_LEGEND.map((fac) => {
    const facLogo = legendFactionLogoUrl(fac.id);
    const subsHtml = fac.subs
      .map((sub) => {
        const img = legendSubBannerUrl(sub.name, fac.id);
        const thumbClass = sub.useFactionLogo ? "faction-legend__thumb faction-legend__thumb--logo" : "faction-legend__thumb";
        return `<li>
          <button type="button" class="faction-legend__row faction-legend__row--sub" data-legend-faction="${fac.id}" data-legend-sub="${escapeHtml(sub.name)}" aria-pressed="false" title="${escapeHtml(sub.name)}">
            <img class="${thumbClass}" src="${img}" alt="" width="44" height="22" loading="lazy" decoding="async" />
            <span class="faction-legend__abbr">${escapeHtml(sub.abbr)}</span>
            <span class="faction-legend__label">${escapeHtml(sub.name)}</span>
          </button>
        </li>`;
      })
      .join("");

    return `<div class="faction-legend__block" data-faction-block="${fac.id}">
      <button type="button" class="faction-legend__row faction-legend__row--major" data-legend-faction="${fac.id}" aria-pressed="false" title="${escapeHtml(fac.label)}">
        <img class="faction-legend__thumb faction-legend__thumb--logo" src="${facLogo}" alt="" width="36" height="36" loading="lazy" decoding="async" />
        <span class="faction-legend__abbr faction-legend__abbr--major">${escapeHtml(fac.abbr)}</span>
        <span class="faction-legend__label faction-legend__label--major">${escapeHtml(fac.label)}</span>
      </button>
      <ul class="faction-legend__subs">${subsHtml}</ul>
    </div>`;
  }).join("");

  root.innerHTML = `<h2 class="faction-legend__title">阵营缩写</h2>${blocks}`;
  if (root.dataset.bound === "1") {
    updateLegendActiveState();
    return;
  }
  root.dataset.bound = "1";

  root.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-legend-faction]");
    if (!btn) return;
    state.faction = btn.dataset.legendFaction;
    state.subfaction = btn.dataset.legendSub || "all";
    syncFactionFilterChips();
    render();
  });
}

function updateSubfactionFilterUI() {
  const section = $("#subfaction-section");
  const group = $("#subfaction-chips");
  const faction = state.faction;

  if (!SUBFACTION_FILTERABLE.has(faction)) {
    section.classList.add("hidden");
    section.setAttribute("aria-hidden", "true");
    group.innerHTML = "";
    state.subfaction = "all";
    return;
  }

  section.classList.remove("hidden");
  section.setAttribute("aria-hidden", "false");
  const parentZh = SUBFACTION_PARENT[faction] || "";
  const subs = subfactionsForFaction(faction);
  const chips = [
    ["all", "全部"],
    ["__common__", `${parentZh}通用`],
    ...subs.map((name) => [name, name]),
  ];

  group.className = "chip-group chip-group--subfaction";
  group.innerHTML = chips
    .map(([id, label, active]) => {
      const isActive =
        id === "all" ? state.subfaction === "all" : state.subfaction === id;
      return `<button type="button" class="chip${isActive ? " active" : ""}" data-value="${escapeHtml(
        id
      )}">${escapeHtml(label)}</button>`;
    })
    .join("");
}

function buildChips() {
  const factions = [
    ["all", "全部", null],
    ["allied", "盟军", FACTION_COLORS.allied],
    ["soviet", "苏联", FACTION_COLORS.soviet],
    ["epsilon", "厄普西隆", FACTION_COLORS.epsilon],
    ["foehn", "焚风", FACTION_COLORS.foehn],
    ["neutral", "中立", FACTION_COLORS.neutral],
  ];

  document.querySelector('[data-filter="faction"]').innerHTML = factions
    .map(
      ([id, label, color]) =>
        `<button type="button" class="chip${id === "all" ? " active" : ""}" data-value="${id}"${
          color ? ` style="--chip-color:${color}"` : ""
        }>${label}</button>`
    )
    .join("");

  renderChipGroup($("#kind-chips"), Object.entries(KIND_LABELS), state.kind);

  document.querySelector('[data-filter="tier"]').innerHTML = TIER_FILTER_ORDER.map(
    (id) =>
      `<button type="button" class="chip${id === "all" ? " active" : ""}" data-value="${id}">${TIER_LABELS[id]}</button>`
  ).join("");

  document.querySelectorAll(".chip-group").forEach((group) => {
    const key = group.dataset.filter;
    if (!key || key === "subfaction") return;
    group.addEventListener("click", (e) => {
      const btn = e.target.closest(".chip");
      if (!btn) return;
      group.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      state[key] = btn.dataset.value;
      if (key === "faction") {
        state.subfaction = "all";
        updateSubfactionFilterUI();
        updateLegendActiveState();
      } else {
        updateLegendActiveState();
      }
      render();
    });
  });

  $("#kind-chips").addEventListener("click", (e) => {
    const btn = e.target.closest(".chip");
    if (!btn) return;
    $("#kind-chips").querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    state.kind = btn.dataset.value;
    state.buildingType = "all";
    state.combatBranch = "all";
    state.combatRole = "all";
    updateCatalogFilterUI();
    render();
  });

  $("#building-type-chips").addEventListener("click", (e) => {
    const btn = e.target.closest(".chip");
    if (!btn) return;
    $("#building-type-chips").querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    state.buildingType = btn.dataset.value;
    render();
  });

  $("#combat-branch-chips").addEventListener("click", (e) => {
    const btn = e.target.closest(".chip");
    if (!btn) return;
    $("#combat-branch-chips").querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    state.combatBranch = btn.dataset.value;
    state.combatRole = "all";
    updateCatalogFilterUI();
    render();
  });

  $("#combat-role-chips").addEventListener("click", (e) => {
    const btn = e.target.closest(".chip");
    if (!btn) return;
    $("#combat-role-chips").querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    state.combatRole = btn.dataset.value;
    render();
  });

  $("#subfaction-chips").addEventListener("click", (e) => {
    const btn = e.target.closest(".chip");
    if (!btn) return;
    const group = $("#subfaction-chips");
    group.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    state.subfaction = btn.dataset.value;
    updateLegendActiveState();
    render();
  });

  renderFactionLegend();
  updateSubfactionFilterUI();
  updateCatalogFilterUI();
}

function parseCost(cost) {
  const n = parseInt(String(cost).replace(/\D/g, ""), 10);
  return Number.isFinite(n) ? n : 0;
}

function parseHp(hp) {
  const m = String(hp).match(/\d+/);
  return m ? parseInt(m[0], 10) : 0;
}

function filteredUnits() {
  let list = [...state.units];
  const q = state.search.trim().toLowerCase();

  if (q) {
    list = list.filter((u) => {
      const blob = [
        u.name,
        u.factionZh,
        u.subfaction,
        u.role,
        u.weapon,
        u.description,
        ...(u.traits || []),
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();
      return blob.includes(q);
    });
  }

  if (state.faction !== "all") {
    list = list.filter((u) => u.faction === state.faction);
  }

  if (state.faction !== "all" && state.subfaction !== "all") {
    if (state.subfaction === "__common__") {
      list = list.filter((u) => !u.subfaction);
    } else {
      list = list.filter((u) => u.subfaction === state.subfaction);
    }
  }

  if (state.kind === "building") {
    list = list.filter((u) => u.catalogKind === "building");
    if (state.buildingType !== "all") {
      list = list.filter((u) => u.buildingType === state.buildingType);
    }
  } else if (state.kind === "combat") {
    list = list.filter((u) => u.catalogKind === "combat");
    if (state.combatBranch !== "all") {
      list = list.filter((u) => u.combatBranch === state.combatBranch);
    }
    if (state.combatRole !== "all") {
      list = list.filter((u) => u.combatRole === state.combatRole);
    }
  }

  if (state.tier !== "all") {
    list = list.filter((u) => u.tierBand === state.tier);
  }

  switch (state.sort) {
    case "cost-asc":
      list.sort((a, b) => parseCost(a.cost) - parseCost(b.cost) || a.name.localeCompare(b.name, "zh"));
      break;
    case "cost-desc":
      list.sort((a, b) => parseCost(b.cost) - parseCost(a.cost) || a.name.localeCompare(b.name, "zh"));
      break;
    case "hp-desc":
      list.sort((a, b) => parseHp(b.hp) - parseHp(a.hp) || a.name.localeCompare(b.name, "zh"));
      break;
    default:
      list.sort((a, b) => a.name.localeCompare(b.name, "zh"));
  }

  return list;
}

function unitThumbUrl(unit) {
  return unit.imageCameo || unit.image || "";
}

function unitArtUrl(unit) {
  return unit.image || unit.imageCameo || "";
}

function thumbHtml(unit) {
  const url = unitThumbUrl(unit);
  if (!url) {
    return `<div class="card-thumb card-thumb--placeholder" aria-hidden="true">${escapeHtml(unit.name.slice(0, 1))}</div>`;
  }
  return `<img class="card-thumb" src="${escapeHtml(url)}" alt="" loading="lazy" referrerpolicy="no-referrer" />`;
}

function applyImage(el, url, alt) {
  if (!url) {
    el.classList.add("hidden");
    el.removeAttribute("src");
    return;
  }
  el.classList.remove("hidden");
  el.src = url;
  el.alt = alt;
}

function renderCard(unit) {
  const color = FACTION_COLORS[unit.faction] || "var(--accent)";
  const sub = [factionAffiliationLabel(unit), catalogDisplayLabel(unit), tierLabel(unit)]
    .filter(Boolean)
    .join(" · ");

  const btn = document.createElement("button");
  btn.type = "button";
  const volk = document.documentElement.dataset.theme === "walkernet";
  btn.className = `card${unit.category === "hero" ? " hero" : ""}${unit.category === "campaign" ? " campaign" : ""}${volk ? " volk-frame" : ""}`;
  btn.style.setProperty("--faction-color", color);
  const flagPath = unitFlagUrl(unit);
  const moOfficial = unitUsesMoOfficialLogo(unit);
  const flagClass = unitUsesSubfactionBanner(unit)
    ? " card-flag--sub"
    : unitUsesFactionLogo(unit) || moOfficial
      ? ` card-flag--logo${moOfficial ? " card-flag--mo" : ""}`
      : "";
  btn.innerHTML = `
    <span class="card-flag${flagClass}" style="background-image:url('${flagPath}')" aria-hidden="true"></span>
    <span class="card-flag-shade" aria-hidden="true"></span>
    <div class="card-row">
      ${thumbHtml(unit)}
      <div class="card-body">
        <div class="card-tags">
          <span class="tag tag-affiliation">${escapeHtml(factionAffiliationLabel(unit))}</span>
          <span class="tag">${escapeHtml(catalogDisplayLabel(unit))}</span>
          ${tierLabel(unit) ? `<span class="tag tag-tier">${tierLabel(unit)}</span>` : ""}
        </div>
        <h3>${escapeHtml(unit.name)}</h3>
        <p class="card-role">${escapeHtml(unit.role || "—")}</p>
        <p class="card-cost">${unit.cost ? `$${escapeHtml(unit.cost)}` : ""}</p>
      </div>
    </div>
  `;
  btn.title = sub;
  btn.addEventListener("click", () => openDetail(unit));
  const img = btn.querySelector("img.card-thumb");
  if (img) {
    img.addEventListener("error", () => {
      const ph = document.createElement("div");
      ph.className = "card-thumb card-thumb--placeholder";
      ph.textContent = unit.name.slice(0, 1);
      img.replaceWith(ph);
    });
  }
  return btn;
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function openDetail(unit) {
  const dialog = $("#detail-dialog");
  const color = FACTION_COLORS[unit.faction];
  $("#detail-faction").textContent = factionAffiliationLabel(unit);
  $("#detail-faction").style.background = color;
  $("#detail-name").textContent = unit.name;
  const flagEl = $("#detail-flag-bg");
  if (flagEl) {
    flagEl.style.backgroundImage = `url("${unitFlagUrl(unit)}")`;
    flagEl.classList.toggle(
      "detail-flag--logo",
      unitUsesFactionLogo(unit) || unitUsesMoOfficialLogo(unit)
    );
    flagEl.classList.toggle("detail-flag--sub", unitUsesSubfactionBanner(unit));
  }
  const subParts = [unit.factionZh, catalogDisplayLabel(unit), tierLabel(unit)].filter(Boolean);
  $("#detail-sub").textContent = subParts.join(" · ");

  applyImage($("#detail-image"), unitArtUrl(unit), `${unit.name} 立绘`);
  const cameoOnly = unit.imageCameo && unit.imageCameo !== unit.image;
  applyImage($("#detail-cameo"), cameoOnly ? unit.imageCameo : "", `${unit.name} 图标`);

  $("#detail-stats").innerHTML = statFields(unit)
    .map(([key, label, fmt]) => {
      const text = label === "渗透解锁" ? fmt(unit) : fmt(unit[key]);
      return `<div><dt>${label}</dt><dd>${escapeHtml(text)}</dd></div>`;
    })
    .join("");

  $("#detail-desc").textContent = unit.description || "暂无背景说明。";

  const traits = unit.traits || [];
  const traitsSection = $("#traits-section");
  if (traits.length) {
    traitsSection.classList.remove("hidden");
    $("#detail-traits").innerHTML = traits.map((t) => `<li>${escapeHtml(t)}</li>`).join("");
  } else {
    traitsSection.classList.add("hidden");
  }

  dialog.showModal();
}

const FACTION_BG_IDS = new Set(["allied", "soviet", "epsilon", "foehn"]);
const preloadedFactionBg = new Set();

function preloadFactionBackgrounds() {
  for (const id of FACTION_BG_IDS) {
    const url = factionBackgroundUrl(id);
    if (!url || preloadedFactionBg.has(id)) continue;
    const img = new Image();
    img.src = url;
    preloadedFactionBg.add(id);
  }
}

function updateFactionBackground() {
  const fac = state.faction;
  const url = factionBackgroundUrl(fac);
  const root = document.documentElement;
  if (url && FACTION_BG_IDS.has(fac)) {
    root.dataset.factionBg = fac;
    root.style.setProperty("--faction-bg-image", `url("${url}")`);
  } else {
    delete root.dataset.factionBg;
    root.style.removeProperty("--faction-bg-image");
  }
}

function render() {
  const list = filteredUnits();
  $("#result-count").textContent = `共 ${list.length} 个条目`;
  const grid = $("#unit-grid");
  grid.replaceChildren(...list.map(renderCard));
  $("#empty").classList.toggle("hidden", list.length > 0);
  updateFactionBackground();
  updateLegendActiveState();
  updateVolkStatus(list.length);
}

const THEME_STORAGE_KEY = "mo-unit-catalog-theme";
let volkClockTimer = null;

function updateVolkStatus(filteredCount) {
  const bar = document.getElementById("volk-status");
  if (!bar || document.documentElement.dataset.theme !== "walkernet") return;
  bar.setAttribute("aria-hidden", "false");
  const clock = document.getElementById("volk-clock");
  if (clock) {
    clock.textContent = new Date().toLocaleTimeString("zh-CN", { hour12: false });
  }
  const meta = document.getElementById("volk-status-meta");
  if (meta && state.meta?.count != null) {
    meta.textContent = `DB:${state.meta.count}`;
  }
  const fil = document.getElementById("volk-filtered");
  if (fil != null && filteredCount !== undefined) {
    fil.textContent = `VISIBLE:${filteredCount}`;
  }
  const statusText = document.getElementById("volk-status-text");
  if (statusText) statusText.textContent = "READY";
}

function syncVolkChrome(themeId) {
  const walkernet = themeId === "walkernet";
  const bar = document.getElementById("volk-status");
  if (bar) bar.setAttribute("aria-hidden", walkernet ? "false" : "true");
  document.querySelectorAll(".card").forEach((el) => {
    el.classList.toggle("volk-frame", walkernet);
  });
  document.querySelector(".filters")?.classList.toggle("volk-frame", walkernet);
  document.querySelector(".main")?.classList.toggle("volk-frame", walkernet);
  if (walkernet) {
    updateVolkStatus();
    if (!volkClockTimer) {
      volkClockTimer = window.setInterval(() => updateVolkStatus(), 1000);
    }
  }
}

function applyTheme(themeId) {
  const id = themeId === "walkernet" ? "walkernet" : "mental";
  document.documentElement.dataset.theme = id;
  localStorage.setItem(THEME_STORAGE_KEY, id);
  document.querySelectorAll("[data-theme-set]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.themeSet === id);
  });
  syncVolkChrome(id);
}

function initTheme() {
  const saved = localStorage.getItem(THEME_STORAGE_KEY);
  applyTheme(saved === "walkernet" ? "walkernet" : "mental");
  document.querySelectorAll("[data-theme-set]").forEach((btn) => {
    btn.addEventListener("click", () => applyTheme(btn.dataset.themeSet));
  });
}

function showBootError(extra) {
  const hint = document.getElementById("boot-error-hint");
  if (hint && extra) {
    hint.innerHTML = `${extra} ${hint.innerHTML}`;
  }
  $("#app")?.classList.add("hidden");
  $("#boot-error")?.classList.remove("hidden");
}

async function boot() {
  if (location.protocol === "file:") {
    return;
  }
  initTheme();
  initBgm();
  preloadFactionBackgrounds();
  try {
    const res = await fetch("data/units.json", { cache: "no-store" });
    if (!res.ok) throw new Error(res.statusText);
    const data = await res.json();
    state.units = data.units || [];
    state.meta = data;

    $("#data-meta").textContent = `Mental Omega ${data.version || ""} · ${data.count} 个条目 · 更新于 ${(data.fetchedAt || "").slice(0, 10)}`;

    buildChips();
    $("#search").addEventListener("input", (e) => {
      state.search = e.target.value;
      render();
    });
    $("#sort").addEventListener("change", (e) => {
      state.sort = e.target.value;
      render();
    });
    $("#dialog-close").addEventListener("click", () => $("#detail-dialog").close());
    $("#detail-dialog").addEventListener("click", (e) => {
      if (e.target === $("#detail-dialog")) $("#detail-dialog").close();
    });

    $("#app").classList.remove("hidden");
    syncVolkChrome(document.documentElement.dataset.theme || "mental");
    render();
  } catch (err) {
    console.error(err);
    const onHttp = location.protocol === "http:" || location.protocol === "https:";
    const extra = onHttp
      ? `加载失败（${err && err.message ? err.message : "未知错误"}）。请确认已运行 <code>./scripts/serve.sh</code>，且地址为 <code>http://127.0.0.1:8765/</code>，不是文件夹里的 index.html。`
      : "";
    showBootError(extra);
  }
}

boot();