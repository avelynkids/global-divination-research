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

const childOnly = resolveDayHour({dateText:"2022-10-10", precision:"branch", branch:"子"});
if (childOnly.dayPillar !== null || childOnly.hourPillar !== null || !childOnly.branchCrossesDayBoundary) {
  throw new Error("branch-only Zi hour must not claim a unique day/hour pillar under zi_zheng");
}
const chouOnly = resolveDayHour({dateText:"2022-10-10", precision:"branch", branch:"丑"});
if (chouOnly.dayPillar !== "丙申" || chouOnly.hourPillar !== "己丑") {
  throw new Error("branch-only Chou hour should resolve day and hour pillars");
}
const exactLateZi = resolveDayHour({dateText:"2022-10-10", precision:"exact", timeText:"23:30"});
if (exactLateZi.dayPillar !== "丙申" || exactLateZi.hourPillar !== "戊子") {
  throw new Error("exact late-Zi clock time should use current civil date under zi_zheng");
}
const approximateMidnight = resolveDayHour({dateText:"2022-10-10", precision:"approximate", timeText:"23:30", uncertaintyValue:"30"});
if (approximateMidnight.dayPillar !== null || approximateMidnight.hourPillar !== null) {
  throw new Error("approximate time crossing midnight must not claim unique day/hour pillars");
}
const unknownTime = resolveDayHour({dateText:"2022-10-10", precision:"unknown"});
if (unknownTime.dayPillar !== "丙申" || unknownTime.hourPillar !== null) {
  throw new Error("unknown birth time should retain date-based day pillar only");
}
const approximateHourBoundary = resolveDayHour({dateText:"2022-10-10", precision:"approximate", timeText:"12:45", uncertaintyValue:"30"});
if (approximateHourBoundary.dayPillar !== "丙申" || approximateHourBoundary.hourPillar !== null || !approximateHourBoundary.crossesHourBoundary) {
  throw new Error("approximate time crossing an hour boundary should retain day pillar only");
}
let invalidDateRejected = false;
try { calculateDayPillar("2022-02-30"); } catch { invalidDateRejected = true; }
if (!invalidDateRejected) throw new Error("invalid Gregorian date must be rejected");

console.log(`PASS: ${cases.days.length} day dates, ${cases.hours.length} day-stem/hour-branch pairs, ${cases.clock_branches.length} clock times, and 6 birth-time uncertainty/validation cases match the Python engine.`);
