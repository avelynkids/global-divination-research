import assert from "node:assert/strict";
import {
  calculateHiddenStemTenGods,
  HIDDEN_STEM_TEN_GOD_RULE_VERSION
} from "../web/hidden-stem-ten-gods.mjs";

const chart = calculateHiddenStemTenGods("丙申", {
  year: "壬寅",
  month: "庚戌",
  hour: "甲午"
});

assert.equal(HIDDEN_STEM_TEN_GOD_RULE_VERSION, "hidden_stem_ten_god_derived_v1");
assert.equal(chart.status, "candidate_source_review_pending");
assert.equal(chart.day_master, "丙");
assert.equal(chart.hidden_stem_data_version, "hidden-stems-nlc-witness-v1");
assert.equal(chart.hidden_stem_source_witness_id, "NLC416-15jh007754-99036");
assert.equal(chart.ten_god_mapping_rule_version, "visible_stem_ten_god_v1");
assert.deepEqual(
  chart.entries.map(entry => entry.entries.map(item => item.ten_god)),
  [
    ["偏印", "比肩", "食神"],
    ["正財", "劫財", "食神"],
    ["偏財", "七殺", "食神"],
    ["劫財", "傷官"]
  ]
);
assert.ok(chart.entries.every(entry => entry.status === "derived_candidate"));

const noMaster = calculateHiddenStemTenGods(null, { year: "壬寅", month: "庚戌" });
assert.equal(noMaster.day_master, null);
assert.equal(noMaster.entries[0].status, "day_master_unavailable");
assert.deepEqual(noMaster.entries[0].hidden_stems, ["甲", "丙", "戊"]);
assert.ok(noMaster.entries[0].entries.every(item => item.ten_god === null));

const partial = calculateHiddenStemTenGods("丙申", { year: "壬寅", month: null, hour: "甲午" });
assert.equal(partial.entries[0].status, "derived_candidate");
assert.equal(partial.entries[1].status, "pillar_unavailable");
assert.equal(partial.entries[3].status, "derived_candidate");

const invalidBranch = calculateHiddenStemTenGods("丙?", { year: "壬X" });
assert.equal(invalidBranch.entries[2].status, "invalid_pillar_branch");
assert.equal(invalidBranch.entries[0].status, "invalid_pillar_branch");

console.log("PASS: derived hidden-stem ten-gods, source/version provenance and partial-input behavior.");
