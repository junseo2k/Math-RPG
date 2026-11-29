"use strict";

const view = document.querySelector("#view");
const data = window.combatCatalog;
const settings = new Map(data.settings.map(field => [field.path, field]));
const edits = new Map();
const invalid = new Set();
const selected = { traits: "LostMoment", relics: "HistoryShard" };
const combo = { trait: "ToughBody", relic: "IronSpring", level: 1 };
const cues = {
  LostMoment: "30의 피해를 받은 뒤 역행합니다. 아래 표시의 보호막 수치를 비교하세요.",
  ReclaimedStrike: "공격하고 역행한 뒤 다시 적중시킵니다. 최근 적 피해를 비교하세요.",
  RepeatingFate: "보스 방에서 역행합니다. 아래 촬영용 표시의 반복 예고 판정은 실제 RepeatCue 코드로 계산합니다.",
  PastAfterimage: "공격하고 역행합니다. 처음 공격한 자리에 잔상이 다시 나타나는지 보세요.",
  SharpSlash: "같은 위치에서 한 번 공격합니다. 최근 적 피해를 비교하세요.",
  ToughBody: "장착 직후 전투 HUD의 최대 HP를 비교하세요.",
  TimeSaving: "역행 직후 시작하는 쿨타임을 비교하세요.",
  TimeRefund: "공격 후 역행한 뒤 다시 적중시킵니다. 적중 직후 쿨타임 감소를 비교하세요.",
  SolarWind: "태양핵을 설치합니다. 범위 안에서 아래 이동 보너스 수치를 비교하세요.",
  WideExpansion: "같은 위치에서 태양핵을 설치합니다. 범위의 반경을 비교하세요.",
  LingeringSun: "태양핵을 설치하고 같은 시간 동안 기다립니다. 설치 영역이 사라지는 시점을 비교하세요.",
  WanderingSun: "태양핵 설치 후 플레이어 위치를 옮깁니다. 태양핵이 플레이어를 따라오는지 보세요.",
  DelayedRelease: "태양핵이 사라질 때 영역 안의 적에게 감속이 적용됩니다.",
  HistoryShard: "공격 후 역행하고 제한 시간 안에 다시 공격합니다. 최근 적 피해를 비교하세요.",
  CrackedPocketWatch: "회피 성공 판정을 만든 뒤 제한 시간 안에 공격합니다. 최근 적 피해를 비교하세요.",
  IronSpring: "장착 직후 전투 HUD의 최대 HP를 비교하세요.",
  BrokenNeedle: "같은 위치에서 한 번 공격합니다. 최근 적 피해를 비교하세요.",
  MoonShard: "회피 성공 판정을 만든 뒤 같은 30의 피해를 줍니다. 남은 HP를 비교하세요.",
  BrokenSundial: "태양핵이 사라진 자리에 잔광이 유지되는지 보세요.",
  SolarConstellation: "태양핵 범위를 벗어났다가 다시 들어갑니다. 아래 충전 요청 표시를 보세요. 일출 게이지는 현재 구현 범위에 없습니다."
};

const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, character => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
})[character]);
const numeric = (path, useEdits = false) => Number((useEdits ? edits.get(path) : undefined) ?? settings.get(path)?.value ?? 0);
const number = value => new Intl.NumberFormat("ko-KR", { maximumFractionDigits: 3 }).format(value);
const percent = value => number(value * 100) + "%";
const itemById = (group, id) => data[group].find(item => item.id === id);
const round = value => value - Math.floor(value) === 0.5 ? 2 * Math.round(value / 2 - 0.25) : Math.round(value);
const damage = value => Math.max(1, round(value));

function clip(id, side, label) {
  const path = "media/" + id + "-" + side + ".gif";
  return '<figure class="clip"><figcaption>' + escapeHTML(label) + '</figcaption>' +
    (data.media.includes(id + "-" + side)
      ? '<img src="' + path + '" alt="' + escapeHTML(label) + ' 비교 영상" width="640" height="360">'
      : '<div class="unavailable subtle">비교 영상 준비 중</div>') + "</figure>";
}

function comparison(id, before = "미장착", after = "장착") {
  return '<div class="comparison">' + clip(id, "off", before) + clip(id, "on", after) + "</div>" +
    '<div><button data-replay>두 영상 다시 재생</button></div>';
}

function description(item) {
  if (!item.levels?.length) return item.description;
  return item.description.replace(/\{0(?::([^}]+))?\}/g, (_, format) => {
    const value = item.levels[0];
    return format?.includes("%") ? percent(value) : number(value);
  });
}

function levelValues(item) {
  const format = item.description.match(/\{0(?::([^}]+))?\}/)?.[1] ?? "";
  let values = (item.levels || []).map((value, index) => [
    "Lv." + (index + 1), format.includes("%") ? percent(value) : number(value)
  ]);
  const solar = path => numeric("SolarCoreSettings." + path);
  if (item.id === "WanderingSun") values = [["반경", number(solar("wanderingSun.radius")) + "m"],
    ["이동", percent(solar("wanderingSun.moveSpeedBonus"))], ["공격", percent(solar("wanderingSun.attackBonus"))],
    ["방어", percent(solar("wanderingSun.damageReduction"))]];
  if (item.id === "DelayedRelease") values = [["감속", percent(solar("delayedRelease.slowRatio"))],
    ["지속", number(solar("delayedRelease.duration")) + "초"]];
  if (item.id === "BrokenSundial") values = [["잔광", number(solar("brokenSundial.duration")) + "초"],
    ["효율", percent(solar("brokenSundial.efficiency"))]];
  if (item.id === "SolarConstellation") values = [["충전 요청", percent(solar("solarConstellation.chargeAmount"))],
    ["태양핵당 최대", number(solar("solarConstellation.maxPerCore")) + "회"]];
  if (!values.length && settings.has("Rewards." + item.id + ".value")) {
    values = [["효과량", item.id === "IronSpring" ? number(item.value) : percent(item.value)]];
    if (item.duration > 0) values.push(["지속", number(item.duration) + "초"]);
  }
  return values.map(([label, value]) => '<span class="pill">' + escapeHTML(label) + " · " + escapeHTML(value) + "</span>").join("");
}

function catalog(tab) {
  const item = itemById(tab, selected[tab]);
  const kind = tab === "traits" ? "특성" : "유물";
  const level = item.levels?.length;
  const listing = data[tab].map(entry => '<button data-item="' + entry.id + '" aria-pressed="' + (entry === item) + '">' +
    escapeHTML(entry.name) + "</button>").join("");
  view.innerHTML = '<div class="catalog"><aside class="side"><h2>' + kind + ' ' + data[tab].length +
    '</h2><div class="list">' + listing + '</div></aside><section class="content">' +
    '<div class="title"><span class="eyebrow">' + kind + '</span><h2>' + escapeHTML(item.name) +
    '</h2><p class="subtle">' + escapeHTML(description(item)).replace(/\n/g, "<br>") + '</p></div>' +
    comparison(item.id, "미장착", level > 1 ? "장착 · Lv." + level : "장착") +
    '<div class="cards"><section class="card"><h3>영상에서 볼 변화</h3><p class="subtle">' +
    escapeHTML(cues[item.id]) + '</p></section><section class="card"><h3>기준 밸런스</h3><div class="pills">' +
    levelValues(item) + '</div></section></div>' +
    '<p class="subtle">본편 전투 씬에서 같은 조건을 재현한 녹화입니다. 아래 수치 막대에는 촬영용 측정값이 표시됩니다.</p></section></div>';
  view.querySelectorAll("[data-item]").forEach(button => button.onclick = () => {
    selected[tab] = button.dataset.item;
    catalog(tab);
    view.querySelector('[aria-pressed="true"]').focus({ preventScroll: true });
  });
}

function calculate(trait, relic, level, useEdits) {
  const get = path => numeric(path, useEdits);
  const t = id => id === trait ? get("Rewards." + id + ".levels[" + (level - 1) + "]") : 0;
  const r = id => id === relic ? get("Rewards." + id + ".value") : 0;
  const b = name => get("CombatBalance." + name);
  const s = name => get("SolarCoreSettings." + name);
  const wandering = trait === "WanderingSun";
  const core = wandering ? "wanderingSun" : "basic";
  const radius = s(core + ".radius") * (1 + (trait === "WideExpansion" ? s("wideExpansion.radiusBonus") : 0));
  const move = s(core + ".moveSpeedBonus") + (trait === "SolarWind" ? s("solarWind.extraMoveSpeedBonus") : 0);
  const attackBonus = t("SharpSlash") + r("BrokenNeedle");
  const oneShot = r("HistoryShard") + r("CrackedPocketWatch");
  const baseHit = b("sword.damage") * b("sword.combo[0].damageMultiplier");
  const result = {
    "최대 HP": number(Math.max(1, b("player.maxHp") + round(t("ToughBody") + r("IronSpring")))),
    "기본 1타 피해": number(damage(baseHit * (1 + attackBonus))),
    "태양핵 반경": number(radius) + "m",
    "태양핵 이동 보너스": percent(move),
    "태양핵 지속": number(s("basic.lifetime") + (trait === "LingeringSun" ? s("lingeringSun.extraLifetime") : 0)) + "초",
    "역행 쿨타임": number(data.rewindCooldown * (1 - t("TimeSaving"))) + "초"
  };
  if (relic === "SolarConstellation") result["태양의 성좌"] = wandering ? "비활성" : "재진입 시 " + percent(s("solarConstellation.chargeAmount")) + " 충전 요청";
  if (relic === "HistoryShard" || relic === "CrackedPocketWatch") result["조건 충족 후 1타"] = number(damage(baseHit * (1 + attackBonus + oneShot)));
  if (trait === "LostMoment") result["피해 30 취소 시 보호막"] = number(damage(30 * t("LostMoment")));
  if (trait === "ReclaimedStrike") result["준 피해 30 취소 시 추가 피해"] = number(damage(30 * t("ReclaimedStrike")));
  if (trait === "TimeRefund") result["첫 적중 시 쿨타임 감소"] = number(t("TimeRefund")) + "초";
  if (trait === "PastAfterimage") result["피해 30의 잔상"] = number(damage(30 * t("PastAfterimage")));
  if (trait === "RepeatingFate") result["반복 예고가 빨라지는 시간"] = number(t("RepeatingFate")) + "초";
  if (trait === "DelayedRelease") result["소멸 시 감속"] = percent(s("delayedRelease.slowRatio"));
  if (relic === "MoonShard") result["회피 성공 후 받는 피해 30"] = number(damage(30 * (1 - r("MoonShard"))));
  if (relic === "BrokenSundial") result["잔광 지속"] = number(s("brokenSundial.duration")) + "초";
  return result;
}

function stats(values) {
  return '<dl class="stats">' + Object.entries(values).map(([key, value]) =>
    "<div><dt>" + escapeHTML(key) + "</dt><dd>" + escapeHTML(value) + "</dd></div>").join("") + "</dl>";
}

function options(items, chosen) {
  return '<option value="">장착 안 함</option>' + items.map(item =>
    '<option value="' + item.id + '"' + (chosen === item.id ? " selected" : "") + ">" + escapeHTML(item.name) + "</option>").join("");
}

function renderCombo() {
  const max = itemById("traits", combo.trait)?.levels.length ?? 1;
  combo.level = Math.min(max, combo.level);
  const hp = combo.trait === "ToughBody" && combo.relic === "IronSpring";
  const sun = combo.trait === "WanderingSun" && combo.relic === "SolarConstellation";
  view.innerHTML = '<section class="content"><div class="title"><h2>특성과 유물 조합</h2>' +
    '<p class="subtle">조합할 항목과 레벨을 고르면 결과를 비교합니다.</p></div><div class="controls">' +
    '<label>특성<select id="trait">' + options(data.traits, combo.trait) + '</select></label>' +
    '<label>특성 레벨<select id="level">' + Array.from({ length: max }, (_, index) =>
      "<option" + (combo.level === index + 1 ? " selected" : "") + ">" + (index + 1) + "</option>").join("") +
    '</select></label><label>유물<select id="relic">' + options(data.relics, combo.relic) + '</select></label></div>' +
    '<div class="cards"><div class="content"><h3>특성만</h3>' + stats(calculate(combo.trait, "", combo.level, true)) +
    '</div><div class="content"><h3>유물만</h3>' + stats(calculate("", combo.relic, 1, true)) +
    '</div></div><h3>동시 장착</h3>' + stats(calculate(combo.trait, combo.relic, combo.level, true)) +
    (hp ? comparison("HpCombo", "강인한 육체 Lv.1", "강인한 육체 Lv.1 + 철의 태엽") :
      sun ? comparison("SunCombo", "태양의 성좌", "태양의 성좌 + 유랑하는 태양") : "") +
    '<p class="subtle">계산은 영구 성장·지형 보정·치명타를 제외한 조건입니다. 동영상에는 기준 밸런스가 적용됩니다.</p></section>';
  for (const key of ["trait", "relic", "level"]) view.querySelector("#" + key).onchange = event => {
    combo[key] = key === "level" ? Number(event.target.value) : event.target.value;
    if (key === "trait") combo.level = 1;
    renderCombo();
    view.querySelector("#" + key).focus({ preventScroll: true });
  };
}

function updateBalance() {
  const before = calculate(combo.trait, combo.relic, combo.level, false);
  const after = calculate(combo.trait, combo.relic, combo.level, true);
  before["치명타 확률"] = percent(numeric("CombatBalance.sword.critChance"));
  after["치명타 확률"] = percent(numeric("CombatBalance.sword.critChance", true));
  before["회피 쿨타임"] = number(numeric("CombatBalance.player.dashCooldown")) + "초";
  after["회피 쿨타임"] = number(numeric("CombatBalance.player.dashCooldown", true)) + "초";
  const preview = Object.fromEntries(Object.entries(after).map(([label, value]) =>
    [label, before[label] !== value ? before[label] + " → " + value : value]));
  document.querySelector("#preview").innerHTML = stats(preview);
  document.querySelector("#balanceStatus").textContent = invalid.size
    ? "유효하지 않은 입력 " + invalid.size + "개를 수정해 주세요." : "변경 " + edits.size + "개";
  document.querySelector("#download").disabled = invalid.size > 0 || edits.size === 0;
}

function updateField(field, input) {
  const raw = input.value.trim();
  const value = Number(raw);
  const valid = field.kind === "Boolean" || (raw !== "" && Number.isFinite(value)
    && Number.isFinite(Math.fround(value))
    && (field.kind !== "Int32" || Number.isInteger(value) && value >= -2147483648 && value <= 2147483647)
    && (!field.hasMin || Math.fround(value) >= field.min)
    && (!field.hasMax || Math.fround(value) <= field.max));
  input.setAttribute("aria-invalid", String(!valid));
  if (!valid) { invalid.add(field.path); return; }
  invalid.delete(field.path);
  const equivalent = field.kind === "Boolean" ? raw === field.value : value === Number(field.value);
  if (equivalent) edits.delete(field.path);
  else edits.set(field.path, field.kind === "Boolean" ? raw : String(value));
}

function renderBalance() {
  invalid.clear();
  view.innerHTML = '<section class="content"><div class="title"><h2>밸런스 조정</h2>' +
    '<p class="subtle">기준값에서 수치를 조정하면 아래 조합의 예상 결과에 반영됩니다.</p></div>' +
    '<h3>' + escapeHTML([combo.trait ? itemById("traits", combo.trait).name + " Lv." + combo.level : "", combo.relic ? itemById("relics", combo.relic).name : ""].filter(Boolean).join(" + ") || "미장착") + '</h3>' +
    '<div id="preview"></div><div class="controls"><label>항목 검색<input id="filter" type="search" placeholder="예: damage, 태양핵, ToughBody"></label>' +
    '<label>범위<select id="category"><option value="">전체</option><option value="CombatBalance.">전투</option>' +
    '<option value="SolarCoreSettings.">태양핵</option><option value="Rewards.">특성·유물</option></select></label>' +
    '<button id="reset">기준값으로 초기화</button><button class="primary" id="download">JSON 프리셋 내보내기</button></div>' +
    '<p id="balanceStatus" role="status" class="subtle"></p><div id="fields" class="fields"></div></section>';
  const fields = document.querySelector("#fields");
  for (const field of data.settings) {
    const node = document.createElement("section");
    const value = edits.get(field.path) ?? field.value;
    const item = [...data.traits, ...data.relics].find(entry => field.path.startsWith("Rewards." + entry.id + "."));
    const label = item ? item.name + " · " + field.path.split(".").at(-1) : field.path;
    node.className = "card setting";
    node.dataset.search = (label + " " + field.path + " " + (field.label || "")).toLowerCase();
    node.dataset.path = field.path;
    const control = field.kind === "Boolean"
      ? '<select><option>True</option><option>False</option></select>'
      : '<input type="number" step="' + (field.kind === "Int32" ? "1" : "any") + '"' +
        (field.hasMin ? ' min="' + field.min + '"' : "") + (field.hasMax ? ' max="' + field.max + '"' : "") + ">";
    node.innerHTML = "<label>" + escapeHTML(label) + control + '</label><p class="base">기준 ' +
      escapeHTML(field.value) + "</p>" + (field.label ? '<p class="subtle">' + escapeHTML(field.label) + "</p>" : "");
    const input = node.querySelector("input,select");
    input.value = value;
    input.oninput = () => { updateField(field, input); updateBalance(); };
    fields.append(node);
  }
  const filter = () => {
    const query = document.querySelector("#filter").value.trim().toLowerCase();
    const category = document.querySelector("#category").value;
    Array.from(fields.children).forEach(node => {
      node.hidden = !node.dataset.search.includes(query) || !node.dataset.path.startsWith(category);
    });
  };
  document.querySelector("#category").onchange = filter;
  document.querySelector("#filter").oninput = filter;
  document.querySelector("#reset").onclick = () => { edits.clear(); renderBalance(); };
  document.querySelector("#download").onclick = () => {
    if (invalid.size || !edits.size) return;
    const changes = [...edits].map(([path, after]) => ({ path, before: settings.get(path).value, after }));
    const href = URL.createObjectURL(new Blob([JSON.stringify({ version: 1, changes }, null, 2)], { type: "application/json" }));
    const link = document.createElement("a");
    link.href = href;
    link.download = "combat-viewer-preset.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(href), 1000);
  };
  updateBalance();
}

view.addEventListener("click", event => {
  if (!event.target.matches("[data-replay]")) return;
  view.querySelectorAll(".clip img").forEach(image => {
    const replacement = image.cloneNode();
    replacement.removeAttribute("src");
    image.replaceWith(replacement);
    replacement.src = image.getAttribute("src").split("?")[0] + "?t=" + Date.now();
  });
});

document.querySelectorAll("[data-tab]").forEach(button => button.onclick = () => {
  if (invalid.size) {
    document.querySelector("#balanceStatus")?.scrollIntoView({ block: "center" });
    return;
  }
  document.querySelector("[aria-current]")?.removeAttribute("aria-current");
  button.setAttribute("aria-current", "page");
  const tab = button.dataset.tab;
  if (tab === "combo") renderCombo();
  else if (tab === "balance") renderBalance();
  else catalog(tab);
  window.scrollTo({ top: 0 });
});
catalog("traits");
