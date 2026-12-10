import fs from "node:fs";
import { yearMonthPillarsAt } from "../web/pillar-utils.mjs";

const payload = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
for (const item of payload.cases) {
  const result = yearMonthPillarsAt(item.instant_utc, payload.events);
  if (result.yearPillar !== item.expected_year || result.monthPillar !== item.expected_month) {
    throw new Error(`${item.label}: expected ${item.expected_year}/${item.expected_month}, got ${result.yearPillar}/${result.monthPillar}`);
  }
  if (result.yearBoundaryUtc !== item.expected_year_boundary_utc ||
      result.monthBoundaryUtc !== item.expected_month_boundary_utc) {
    throw new Error(`${item.label}: microsecond boundary trace mismatch`);
  }
}
console.log(`PASS: ${payload.cases.length} year/month pillar instants and boundary traces match the Python engine.`);
