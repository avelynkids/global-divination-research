import assert from "node:assert/strict";
import fs from "node:fs";
import { calculateVisibleStemTenGods, tenGodForStems, TEN_GOD_RULE_VERSION } from "../web/ten-god.mjs";

const fixture = JSON.parse(fs.readFileSync("data/ten_god_mapping.json", "utf8"));
assert.equal(fixture.entries.length, 100);
for (const item of fixture.entries) {
  assert.equal(
    tenGodForStems(item.day_master, item.target_stem),
    item.ten_god,
    item.day_master + " -> " + item.target_stem
  );
}
for (const value of ["", "甲木", "子", null, "toString", "constructor", "__proto__"]) {
  assert.throws(() => tenGodForStems(value, "甲"), RangeError);
  assert.throws(() => tenGodForStems("甲", value), RangeError);
}
const chart = calculateVisibleStemTenGods("丙申", {
  year: "壬寅", month: "庚戌", hour: "甲午"
});
assert.equal(chart.rule_version, TEN_GOD_RULE_VERSION);
assert.equal(chart.day_master, "丙");
assert.deepEqual(chart.entries.map(x => x.ten_god), ["七殺", "偏財", "比肩", "偏印"]);
const partial = calculateVisibleStemTenGods("丙申", { year: null, month: "庚戌", hour: null });
assert.deepEqual(partial.entries.map(x => x.status), [
  "unavailable", "computed_visible_stem_only", "computed_visible_stem_only", "unavailable"
]);
const noDayMaster = calculateVisibleStemTenGods(null, {});
assert.equal(noDayMaster.status, "day_master_unavailable");
assert.ok(noDayMaster.entries.every(x => x.ten_god === null));
console.log("PASS: 100 ten-god stem pairs, invalid inputs, full and partial visible-stem chart mapping.");
