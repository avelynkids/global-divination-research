import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const path = new URL("../data/research/ziping-zhenquan-month-command-candidates.v0.1.json", import.meta.url);
const catalog = JSON.parse(await readFile(path, "utf8"));

const baselineId = "NLC416-13jh002326-46443";
assert.equal(catalog.status, "research_only");
assert.equal(catalog.executable, false);
assert.equal(catalog.formal_acceptance, false);

assert.deepEqual(catalog.formal_rule_baseline, {
  witness_id: baselineId,
  edition: "1926 文明書局《淵海子平 子平真詮》第二卷",
  role: "sole_primary_text_witness",
  formal_rule_adoption: true,
  body_page_collation_status: "not_completed",
  policy: "Only this witness may support formal v1 rule adoption after page-level collation and tests."
});

assert.equal(catalog.secondary_witnesses_policy.role, "collation_only");
assert.equal(catalog.secondary_witnesses_policy.formal_rule_adoption, false);
assert.equal(catalog.secondary_witnesses_policy.may_replace_primary, false);
assert.equal(catalog.secondary_witnesses_policy.may_fill_missing_or_illegible_text, false);
assert.equal(catalog.secondary_witnesses_policy.cross_version_rule_merging, "prohibited");
assert.match(catalog.secondary_witnesses_policy.on_primary_source_gap, /insufficient_source/);

const primary = catalog.text_witnesses.filter((w) => w.witness_id === baselineId);
assert.equal(primary.length, 1, "there must be exactly one selected primary witness");
assert.equal(primary[0].role, "sole_primary_text_witness");

const secondary = catalog.text_witnesses.filter((w) => w.witness_id !== baselineId);
assert.ok(secondary.length >= 1, "comparison witnesses should remain explicitly secondary");
for (const witness of secondary) {
  assert.equal(witness.role, "collation_only", witness.witness_id);
  assert.equal(witness.formal_rule_adoption, false, witness.witness_id);
  assert.equal(witness.may_fill_primary_source_gaps, false, witness.witness_id);
}

assert.equal(catalog.rules.length, 7);
for (const rule of catalog.rules) {
  assert.equal(rule.evidence_status.includes("1926_verified"), false, rule.rule_id);
  assert.notEqual(rule.implementation_status, "verified_rule", rule.rule_id);
}

console.log("PASS: single formal 1926 witness, collation-only secondary witnesses, no cross-version rule adoption.");
