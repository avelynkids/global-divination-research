import fs from "node:fs";
import { calculateFourPillarsExact } from "../web/bazi-engine.mjs";

const payload = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
for (const item of payload.cases) {
  const result = calculateFourPillarsExact({
    dateText:item.date,
    timeText:item.time,
    ianaTimezone:item.zone,
    timezoneDatabase:payload.timezone_database,
    solarTermEvents:payload.solar_events,
    fold:item.fold
  });
  const expected = item.expected;
  const fields = [
    ["yearPillar","year_pillar"],
    ["monthPillar","month_pillar"],
    ["dayPillar","day_pillar"],
    ["hourPillar","hour_pillar"],
    ["utcOffsetSeconds","utc_offset_seconds"],
    ["timezoneDatabaseVersion","timezone_database_version"],
    ["timezoneFold","timezone_fold"],
    ["dayBoundaryRule","day_boundary_rule"],
    ["calculationStatus","calculation_status"]
  ];
  for (const [actualKey, expectedKey] of fields) {
    if (result[actualKey] !== expected[expectedKey]) {
      throw new Error(`${item.label}: ${actualKey} expected ${expected[expectedKey]}, got ${result[actualKey]}`);
    }
  }
  if (Date.parse(result.birthTimeUtc) !== Date.parse(expected.birth_instant_utc) ||
      Date.parse(result.yearBoundaryUtc) !== Date.parse(expected.year_boundary_utc) ||
      Date.parse(result.monthBoundaryUtc) !== Date.parse(expected.month_boundary_utc)) {
    throw new Error(`${item.label}: UTC instant or boundary trace mismatch`);
  }
}
console.log(`PASS: ${payload.cases.length} exact-time four-pillar browser calculations match Python, including DST fold handling.`);
