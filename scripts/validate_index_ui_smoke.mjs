import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const root = process.cwd();
const html = fs.readFileSync(path.join(root, "index.html"), "utf8");
const startMarker = '<script type="module">';
const endMarker = '</script>';
const start = html.indexOf(startMarker);
const end = html.indexOf(endMarker, start);
assert(start >= 0 && end > start, "index.html module script must exist");
assert.match(html, /<nav class="top-nav" aria-label="主要導覽">/);
assert.match(html, /href="#calculator"/);
assert.match(html, /href="#method"/);
assert.match(html, /href="#privacy"/);
assert.match(html, /id="calculator"/);
assert.match(html, /id="method"/);
assert.match(html, /id="privacy"/);
assert.match(html, /尚未提供/);
assert.match(html, /《子平真詮》月令格局正式判定/);
assert.match(html, /地支藏干與藏干十神（候選）/);
assert.match(html, /五行表層出現次數（候選統計）/);
assert.match(html, /大運排盤（候選規則）/);
assert.match(html, /傳統大運排運性別/);
assert.match(html, /不計藏干、納音或季節權重/);
assert.match(html, /單一掃描見證/);
assert.match(html, /出生資料只在目前瀏覽器頁面記憶體中處理/);
assert.match(html, /研究預覽，不是正式驗收/);

const inlineModule = html.slice(start + startMarker.length, end);
const tempModule = path.join(root, ".index-ui-smoke.mjs");
fs.writeFileSync(tempModule, inlineModule, "utf8");

class ClassList {
  constructor() { this.values = new Set(["hidden"]); }
  add(value) { this.values.add(value); }
  remove(value) { this.values.delete(value); }
  toggle(value, force) {
    if (force === undefined) {
      if (this.values.has(value)) this.values.delete(value);
      else this.values.add(value);
    } else if (force) this.values.add(value);
    else this.values.delete(value);
  }
  contains(value) { return this.values.has(value); }
}
function element(value = "") {
  return {
    value,
    checked:false,
    required:false,
    textContent:"",
    innerHTML:"",
    listeners:{},
    classList:new ClassList(),
    addEventListener(name, callback) { this.listeners[name] = callback; },
    reportValidity() { return true; },
    setCustomValidity() {},
    click() { this.wasClicked = true; },
    remove() {}
  };
}
const ids = [
  "birth-form","clock-fields","branch-field","birth-time","uncertainty","birth-branch",
  "uncertainty-field","timezone","timezone-custom-field","timezone-custom","fold-field",
  "timezone-fold","empty-state","result-state","calculation-notice","summary","birth-date",
  "birth-place","birth-sex","major-luck-output","five-element-occurrences","five-element-status","year-pillar-value","month-pillar-value","day-pillar-value","hour-pillar-value","export-record","visible-ten-gods","hidden-stem-ten-gods","basic-reference-data"
];
const elements = Object.fromEntries(ids.map(id => [id, element()]));
elements["timezone"].value = "Asia/Taipei";
elements["birth-date"].value = "2022-10-10";
elements["birth-place"].value = "Taipei";
elements["birth-sex"].value = "male";
elements["birth-time"].value = "12:00";
elements["export-record"].hidden = true;
elements["uncertainty"].value = "30";
elements["birth-branch"].value = "子時";
const precision = ["exact","approximate","branch","unknown"].map(value => {
  const item = element(value);
  item.checked = value === "exact";
  return item;
});
elements["birth-form"].reportValidity = () => true;
const createdLinks = [];
let exportedBlob = null;
const originalCreateObjectURL = URL.createObjectURL;
const originalRevokeObjectURL = URL.revokeObjectURL;
URL.createObjectURL = blob => { exportedBlob = blob; return "blob:smoke-test"; };
URL.revokeObjectURL = () => {};
globalThis.document = {
  body:{appendChild(link){createdLinks.push(link);}},
  createElement(tag) {
    if (tag !== "a") throw new Error("Unexpected element type: " + tag);
    const link = element();
    return link;
  },
  getElementById(id) {
    if (!elements[id]) throw new Error("Unexpected element id: " + id);
    return elements[id];
  },
  querySelectorAll(selector) {
    if (selector !== 'input[name="precision"]') throw new Error("Unexpected selector: " + selector);
    return precision;
  }
};
globalThis.fetch = async url => {
  const relative = String(url).replace(/^\.\//, "");
  const file = path.join(root, relative);
  if (!fs.existsSync(file)) return {ok:false,status:404,json:async()=>({})};
  return {
    ok:true,
    status:200,
    json:async()=>JSON.parse(fs.readFileSync(file,"utf8")),
    text:async()=>fs.readFileSync(file,"utf8")
  };
};

function setPrecision(value) {
  precision.forEach(item => { item.checked = item.value === value; });
}
async function submit() {
  await elements["birth-form"].listeners.submit({preventDefault(){}});
}

try {
  await import(pathToFileURL(tempModule).href + "?smoke=1");

  await submit();
  assert.equal(elements["year-pillar-value"].textContent, "壬寅");
  assert.equal(elements["month-pillar-value"].textContent, "庚戌");
  assert.equal(elements["day-pillar-value"].textContent, "丙申");
  assert.equal(elements["hour-pillar-value"].textContent, "甲午");
  assert.match(elements["calculation-notice"].innerHTML, /非正式驗收/);
  assert.match(elements["summary"].innerHTML, /2022-10-10T04:00:00.000Z/);
  assert.equal(elements["export-record"].hidden, false);
  elements["export-record"].listeners.click();
  assert.equal(createdLinks.length, 1);
  assert.match(createdLinks[0].download, /2022-10-10/);
  assert.equal(createdLinks[0].wasClicked, true);
  const exactRecord = JSON.parse(await exportedBlob.text());
  assert.equal(exactRecord.schema_version, "bazi-calculation-record-v1");
  assert.equal(exactRecord.major_luck.rule_version, "sanming-tonghui-yuanhai-jie-interval-v0.1.0");
  assert.equal(exactRecord.major_luck.status, "candidate");
  assert.equal(exactRecord.major_luck.direction.direction, "backward");
  assert.equal(exactRecord.major_luck.major_luck_pillars[0].pillar, "己酉");
  assert.ok(exactRecord.major_luck.start_age);
  assert.match(elements["major-luck-output"].innerHTML, /逆行/);
  assert.match(elements["major-luck-output"].innerHTML, /己酉/);
  assert.equal(exactRecord.result.year_pillar, "壬寅");
  assert.equal(exactRecord.visible_stem_ten_gods.rule_version, "visible_stem_ten_god_v1");
  assert.deepEqual(exactRecord.visible_stem_ten_gods.entries.map(x => x.ten_god), ["七殺","偏財","比肩","偏印"]);
  assert.equal(exactRecord.hidden_stem_ten_gods.rule_version, "hidden_stem_ten_god_derived_v1");
  assert.equal(exactRecord.hidden_stem_ten_gods.hidden_stem_source_witness_id, "NLC416-15jh007754-99036");
  assert.deepEqual(exactRecord.hidden_stem_ten_gods.entries.map(x => x.entries.map(y => y.ten_god)), [["偏印","比肩","食神"],["正財","劫財","食神"],["偏財","七殺","食神"],["劫財","傷官"]]);
  assert.equal(exactRecord.input.geographic_coordinates, null);
  assert.equal(exactRecord.system.school, "子平真詮核心版本（專案規格）");
  assert.equal(exactRecord.validation_coverage.evidence_level, "official_minute_level_references");
  assert.match(elements["summary"].innerHTML, /official_minute_level_references/);
  assert.match(elements["visible-ten-gods"].innerHTML, /七殺/);
  assert.match(elements["visible-ten-gods"].innerHTML, /偏財/);
  assert.match(elements["hidden-stem-ten-gods"].innerHTML, /偏印/);
  assert.match(elements["hidden-stem-ten-gods"].innerHTML, /七殺/);
  assert.match(elements["basic-reference-data"].innerHTML, /金箔金/);
  assert.match(elements["basic-reference-data"].innerHTML, /釵釧金/);
  assert.match(elements["basic-reference-data"].innerHTML, /山下火/);
  assert.match(elements["basic-reference-data"].innerHTML, /沙中金/);
  assert.match(elements["basic-reference-data"].innerHTML, /病/);
  assert.equal(exactRecord.reference_data.data_version, "ziping-foundational-reference-v1.0.0");
  assert.equal(exactRecord.reference_data.surface_five_element_occurrences.rule_version, "surface-five-element-occurrence-v1");
  assert.equal(exactRecord.reference_data.surface_five_element_occurrences.status, "complete");
  assert.deepEqual(exactRecord.reference_data.surface_five_element_occurrences.counts, {"木":2,"火":2,"土":1,"金":2,"水":1});
  assert.equal(exactRecord.reference_data.surface_five_element_occurrences.total_occurrences, 8);
  assert.match(elements["five-element-occurrences"].innerHTML, /木/);
  assert.match(elements["five-element-status"].textContent, /四柱完整/);
  assert.equal(exactRecord.reference_data.pillars.day.nayin.nayin, "山下火");
  assert.deepEqual(exactRecord.reference_data.pillars.day.xun_kong.emptyBranches, ["辰","巳"]);
  assert.equal(exactRecord.reference_data.pillars.year.twelve_growth.stage, "病");
  assert.equal(exactRecord.result.day_hour_trace.day_pillar, "丙申");
  assert.equal(exactRecord.calculation_trace.year_month_boundaries.year_boundary_term, "立春");
  assert.equal(exactRecord.calculation_trace.day_hour.hour_branch, "午");
  assert.match(exactRecord.data_provenance.delta_t_model_note, /Skyfield 1.55/);
  assert.equal(exactRecord.data_provenance.timezone_database_version, "2026f");

  elements["birth-time"].value = "23:00:01";
  await submit();
  assert.equal(elements["day-pillar-value"].textContent, "丙申");
  assert.equal(elements["hour-pillar-value"].textContent, "戊子");

  elements["birth-date"].value = "2024-11-03";
  elements["birth-time"].value = "01:30";
  elements["timezone"].value = "America/New_York";
  await submit();
  assert.equal(elements["fold-field"].classList.contains("hidden"), false);
  assert.equal(elements["timezone-fold"].required, true);
  elements["timezone-fold"].value = "1";
  await submit();
  assert.match(elements["summary"].innerHTML, /2024-11-03T06:30:00.000Z/);
  assert.equal(elements["fold-field"].classList.contains("hidden"), true);

  elements["birth-date"].value = "2024-03-10";
  elements["birth-time"].value = "02:30";
  await submit();
  assert.match(elements["calculation-notice"].innerHTML, /does not exist/);

  elements["birth-date"].value = "2022-10-10";
  elements["timezone"].value = "Asia/Taipei";
  setPrecision("branch");
  elements["birth-branch"].value = "子時";
  await submit();
  assert.equal(elements["day-pillar-value"].textContent, "丙申");
  assert.equal(elements["hour-pillar-value"].textContent, "戊子");
  assert.equal(elements["year-pillar-value"].textContent, "壬寅");
  assert.equal(elements["month-pillar-value"].textContent, "庚戌");
  assert.match(elements["major-luck-output"].innerHTML, /起運歲數未計/);

  setPrecision("approximate");
  elements["birth-time"].value = "23:30";
  elements["uncertainty"].value = "30";
  await submit();
  assert.equal(elements["day-pillar-value"].textContent, "待確認");
  assert.equal(elements["hour-pillar-value"].textContent, "待確認");
  assert.match(elements["visible-ten-gods"].innerHTML, /未能確定/);
  assert.equal(elements["year-pillar-value"].textContent, "壬寅");
  assert.equal(elements["month-pillar-value"].textContent, "庚戌");

  setPrecision("unknown");
  await submit();
  assert.equal(elements["day-pillar-value"].textContent, "丙申");
  assert.equal(elements["hour-pillar-value"].textContent, "待確認");
  assert.match(elements["basic-reference-data"].innerHTML, /柱位未能確定/);
  assert.match(elements["five-element-status"].textContent, /部分統計/);
  assert.match(elements["major-luck-output"].innerHTML, /起運歲數未計/);
  assert.match(elements["visible-ten-gods"].innerHTML, /比肩/);
  assert.match(elements["visible-ten-gods"].innerHTML, /未能確定/);
  assert.equal(elements["year-pillar-value"].textContent, "壬寅");
  assert.equal(elements["month-pillar-value"].textContent, "庚戌");

  elements["birth-date"].value = "2022-03-05";
  await submit();
  assert.equal(elements["year-pillar-value"].textContent, "多種可能");
  assert.equal(elements["month-pillar-value"].textContent, "多種可能");
  assert.match(elements["calculation-notice"].innerHTML, /存在多組可能值/);
  assert.match(elements["calculation-notice"].innerHTML, /驚蟄/);
  elements["export-record"].listeners.click();
  const uncertainRecord = JSON.parse(await exportedBlob.text());
  assert.equal(uncertainRecord.result.year_month_possibilities.status, "ambiguous");
  assert.equal(uncertainRecord.result.year_month_possibilities.possible_pairs.length, 2);
  assert.ok(uncertainRecord.result.year_month_possibilities.jie_boundaries_in_interval.length > 0);

  setPrecision("branch");
  elements["birth-branch"].value = "亥時";
  await submit();
  assert.equal(elements["year-pillar-value"].textContent, "多種可能");
  assert.equal(elements["month-pillar-value"].textContent, "多種可能");

  setPrecision("exact");
  elements["birth-date"].value = "1970-06-01";
  elements["birth-time"].value = "12:00";
  await submit();
  assert.match(elements["calculation-notice"].innerHTML, /日期級參考範圍/);
  elements["export-record"].listeners.click();
  const historicalRecord = JSON.parse(await exportedBlob.text());
  assert.equal(historicalRecord.validation_coverage.evidence_level, "official_date_only_references");
  assert.equal(historicalRecord.validation_coverage.total_references, 1008);
  assert.equal(historicalRecord.validation_coverage.boundary_exceptions[0].term_name, "大寒");
  assert.match(historicalRecord.validation_coverage.boundary_exception_impact, /不是子平月令交界/);

  console.log("PASS: browser form smoke test covers exact four pillars, foundational reference-data display/export, DST fold/gap, branch-only, approximate midnight, unknown time, jie-boundary ambiguity, local calculation-record export, and year-range evidence levels.");
} finally {
  URL.createObjectURL = originalCreateObjectURL;
  URL.revokeObjectURL = originalRevokeObjectURL;
  fs.unlinkSync(tempModule);
}
