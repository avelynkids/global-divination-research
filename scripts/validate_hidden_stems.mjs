import assert from "node:assert/strict";
import {
  EARTHLY_BRANCHES,
  HIDDEN_STEMS_DATA_VERSION,
  HIDDEN_STEMS_SOURCE,
  HIDDEN_STEMS_VERSE,
  getHiddenStems,
  getHiddenStemRecord
} from "../web/hidden-stems.mjs";

const expected = {
  "子": ["癸"],
  "丑": ["癸", "辛", "己"],
  "寅": ["甲", "丙", "戊"],
  "卯": ["乙"],
  "辰": ["乙", "戊", "癸"],
  "巳": ["庚", "丙", "戊"],
  "午": ["丁", "己"],
  "未": ["乙", "己", "丁"],
  "申": ["庚", "壬", "戊"],
  "酉": ["辛"],
  "戌": ["辛", "丁", "戊"],
  "亥": ["壬", "甲"]
};

assert.equal(HIDDEN_STEMS_DATA_VERSION, "hidden-stems-nlc-witness-v1");
assert.equal(HIDDEN_STEMS_SOURCE.witness_id, "NLC416-15jh007754-99036");
assert.equal(HIDDEN_STEMS_SOURCE.printed_page, "三六");
assert.equal(HIDDEN_STEMS_SOURCE.pdf_page, 54);
assert.equal(HIDDEN_STEMS_SOURCE.status, "single_witness_transcribed_not_cross_edition_collated");
assert.match(HIDDEN_STEMS_VERSE, /^子宮癸水在其中/);
assert.match(HIDDEN_STEMS_VERSE, /亥藏壬甲是真蹤。$/);
assert.deepEqual(EARTHLY_BRANCHES, Object.keys(expected));
assert.equal(Object.values(expected).flat().length, 28);

for (const [branch, stems] of Object.entries(expected)) {
  assert.deepEqual(getHiddenStems(branch), stems, branch);
  const record = getHiddenStemRecord(branch);
  assert.deepEqual(record.hidden_stems, stems);
  assert.equal(record.sequence_semantics, "order_in_source_verse_only");
  assert.equal(record.source_witness_id, HIDDEN_STEMS_SOURCE.witness_id);
  assert.equal(record.data_version, HIDDEN_STEMS_DATA_VERSION);
}

// The returned array must not mutate the frozen source mapping.
const mutableCopy = getHiddenStems("丑");
mutableCopy.reverse();
assert.deepEqual(getHiddenStems("丑"), expected["丑"]);

for (const invalid of ["", "甲", "子水", null, "toString", "constructor", "__proto__"]) {
  assert.throws(() => getHiddenStems(invalid), RangeError);
}

console.log("PASS: 12 branches, 28 hidden-stem entries, source witness metadata and order semantics.");
