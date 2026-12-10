import fs from "node:fs";
import {
  calculateDayPillar,
  calculateHourPillar,
  hourBranchFromTime,
  resolveDayHour
} from "../web/pillar-utils.mjs";

const cases = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
for (const item of cases.days) {
  const actual = calculateDayPillar(item.date);
  if (actual !== item.expected) throw new Error(`day mismatch ${item.date}: ${actual} !== ${item.expected}`);
}
for (const item of cases.hours) {
  const actual = calculateHourPillar(item.day_stem + "子", item.branch);
  if (actual !== item.expected) throw new Error(`hour mismatch ${item.day_stem} ${item.branch}: ${actual} !== ${item.expected}`);
}
for (const item of cases.clock_branches) {
  const actual = hourBranchFromTime(item.time);
  if (actual !== item.expected) throw new Error(`clock branch mismatch ${item.time}: ${actual} !== ${item.expected}`);
}

for (const item of cases.uncertainty) {
  const actual = resolveDayHour({
    dateText:item.date,
    precision:item.precision,
    timeText:item.time,
    uncertaintyValue:item.uncertainty_minutes === null ? "unknown" : String(item.uncertainty_minutes),
    branch:item.branch
  });
  const expected = item.expected;
  const pairs = [
    ["dayPillar","day_pillar"],
    ["hourPillar","hour_pillar"],
    ["hourBranch","hour_branch"],
    ["crossesMidnight","crosses_midnight"],
    ["crossesHourBoundary","crosses_hour_boundary"]
  ];
  for (const [actualKey, expectedKey] of pairs) {
    if (actual[actualKey] !== expected[expectedKey]) {
      throw new Error(`${item.label}: ${actualKey} expected ${expected[expectedKey]}, got ${actual[actualKey]}`);
    }
  }
}
for (const invalidDate of cases.invalid_dates) {
  let rejected = false;
  try { calculateDayPillar(invalidDate); } catch { rejected = true; }
  if (!rejected) throw new Error("invalid Gregorian date must be rejected: " + invalidDate);
}

console.log(`PASS: ${cases.days.length} day dates, ${cases.hours.length} day-stem/hour-branch pairs, ${cases.clock_branches.length} clock times, and ${cases.uncertainty.length} birth-time uncertainty cases match the Python engine.`);
