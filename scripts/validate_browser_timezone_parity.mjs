import fs from "node:fs";
import { localCivilToUtc } from "../web/timezone-utils.mjs";

const cases = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const timezoneDatabase = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
if (timezoneDatabase.tzdb_version !== cases.tzdb_version) throw new Error("Timezone database version mismatch");

for (const item of cases.valid) {
  const result = localCivilToUtc({
    dateText:item.date,
    timeText:item.time,
    ianaTimezone:item.zone,
    timezoneDatabase,
    fold:item.fold
  });
  if (Date.parse(result.instantUtc) !== Date.parse(item.expected_utc) ||
      result.utcOffsetSeconds !== item.expected_offset_seconds ||
      result.fold !== item.expected_fold ||
      result.timezoneDatabaseVersion !== cases.tzdb_version) {
    throw new Error(`${item.label}: browser result ${JSON.stringify(result)} does not match Python ${JSON.stringify(item)}`);
  }
}
for (const item of cases.invalid) {
  let rejected = false;
  try {
    localCivilToUtc({
      dateText:item.date,
      timeText:item.time,
      ianaTimezone:item.zone,
      timezoneDatabase,
      fold:item.fold
    });
  } catch {
    rejected = true;
  }
  if (!rejected) throw new Error(`${item.label}: invalid local time was not rejected`);
}
console.log(`PASS: ${cases.valid.length} valid and ${cases.invalid.length} invalid/fold timezone cases match Python tzdb ${cases.tzdb_version}.`);
