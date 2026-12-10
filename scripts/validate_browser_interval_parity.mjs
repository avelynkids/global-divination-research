import fs from "node:fs";
import { yearMonthPillarsForPrecision } from "../web/bazi-engine.mjs";

const [casesPath, solarTermsPath, timezonePath] = process.argv.slice(2);
if (!casesPath || !solarTermsPath || !timezonePath) {
  throw new Error("usage: node validate_browser_interval_parity.mjs CASES_JSON SOLAR_TERMS_JSON TZDB_JSON");
}
const cases = JSON.parse(fs.readFileSync(casesPath, "utf8"));
const solarTerms = JSON.parse(fs.readFileSync(solarTermsPath, "utf8"));
const timezoneDatabase = JSON.parse(fs.readFileSync(timezonePath, "utf8"));
if (cases.tzdb_version !== timezoneDatabase.tzdb_version) {
  throw new Error("Timezone database version mismatch in interval parity fixture");
}

for (const item of cases.cases) {
  const actual = yearMonthPillarsForPrecision({
    dateText:item.date,
    precision:item.precision,
    timeText:item.time,
    uncertaintyMinutes:item.uncertainty_minutes === null ? "unknown" : item.uncertainty_minutes,
    branch:item.branch,
    ianaTimezone:item.iana_timezone,
    timezoneDatabase,
    solarTermEvents:solarTerms.events
  });
  const expected = item.expected;
  const comparable = [
    ["status","status"],
    ["year_month_determinate","year_month_determinate"],
    ["valid_interval_count","valid_interval_count"],
    ["possible_pairs","possible_pairs"]
  ];
  for (const [actualKey, expectedKey] of comparable) {
    if (JSON.stringify(actual[actualKey]) !== JSON.stringify(expected[expectedKey])) {
      throw new Error(item.label + ": " + actualKey + " mismatch; expected " +
        JSON.stringify(expected[expectedKey]) + ", got " + JSON.stringify(actual[actualKey]));
    }
  }
  const actualBoundaries = actual.jie_boundaries_in_interval.map(item => ({
    term_name:item.term_name,
    instant_utc:item.instant_utc,
    included_sides:item.included_sides,
    interval_indices:item.interval_indices
  }));
  const expectedBoundaries = expected.jie_boundaries_in_interval.map(item => ({
    term_name:item.term_name,
    instant_utc:item.instant_utc,
    included_sides:item.included_sides,
    interval_indices:item.interval_indices
  }));
  if (JSON.stringify(actualBoundaries) !== JSON.stringify(expectedBoundaries)) {
    throw new Error(item.label + ": Jie boundary trace mismatch");
  }
}
console.log("PASS: " + cases.cases.length + " uncertain-time year/month interval cases match Python, including jie boundaries, DST fold/gap, and skipped civil date.");
