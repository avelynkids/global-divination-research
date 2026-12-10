export const BAZI_ENGINE_VERSION = "bazi-engine-v1";

import { localCivilToUtc, offsetAtUtcMilliseconds } from "./timezone-utils.mjs";
import { JIE_TO_MONTH_BRANCH, resolveDayHour, utcInstantToEpochMicroseconds, yearMonthPillarsAt } from "./pillar-utils.mjs";

export function calculateFourPillarsExact({
  dateText,
  timeText,
  ianaTimezone,
  timezoneDatabase,
  solarTermEvents,
  fold = null,
  dayBoundaryRule = "zi_zheng"
}) {
  if (dayBoundaryRule !== "zi_zheng") {
    throw new RangeError("Browser exact-time engine currently supports the explicit zi_zheng day-boundary rule only");
  }
  const normalizedBirthTime = localCivilToUtc({
    dateText,
    timeText,
    ianaTimezone,
    timezoneDatabase,
    fold
  });
  const yearMonth = yearMonthPillarsAt(normalizedBirthTime.instantUtc, solarTermEvents);
  const dayHour = resolveDayHour({
    dateText,
    timeText,
    precision:"exact",
    uncertaintyValue:"0"
  });
  if (!dayHour.dayPillar || !dayHour.hourPillar) {
    throw new Error("Exact local time did not produce a unique day/hour pillar");
  }
  return {
    yearPillar:yearMonth.yearPillar,
    monthPillar:yearMonth.monthPillar,
    dayPillar:dayHour.dayPillar,
    hourPillar:dayHour.hourPillar,
    birthTimeLocal:dateText + "T" + timeText,
    birthTimeUtc:normalizedBirthTime.instantUtc,
    timezone:normalizedBirthTime.timezone,
    utcOffsetSeconds:normalizedBirthTime.utcOffsetSeconds,
    timezoneDatabaseVersion:normalizedBirthTime.timezoneDatabaseVersion,
    timezoneFold:normalizedBirthTime.fold,
    yearBoundaryTerm:yearMonth.yearBoundaryTerm,
    yearBoundaryUtc:yearMonth.yearBoundaryUtc,
    monthBoundaryTerm:yearMonth.monthBoundaryTerm,
    monthBoundaryUtc:yearMonth.monthBoundaryUtc,
    dayHourTrace:dayHour,
    dayBoundaryRule,
    calculationStatus:"candidate_partial_validation_not_full_year_acceptance"
  };
}


const BRANCH_INTERVALS_MINUTES = Object.freeze({
  "子":[[0,60],[1380,1440]],
  "丑":[[60,180]],
  "寅":[[180,300]],
  "卯":[[300,420]],
  "辰":[[420,540]],
  "巳":[[540,660]],
  "午":[[660,780]],
  "未":[[780,900]],
  "申":[[900,1020]],
  "酉":[[1020,1140]],
  "戌":[[1140,1260]],
  "亥":[[1260,1380]]
});

function localDateStartMicroseconds(dateText) {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(dateText || "");
  if (!match) throw new TypeError("dateText must use YYYY-MM-DD");
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const milliseconds = Date.UTC(year, month - 1, day);
  const check = new Date(milliseconds);
  if (check.getUTCFullYear() !== year || check.getUTCMonth() !== month - 1 || check.getUTCDate() !== day) {
    throw new RangeError("Invalid Gregorian date");
  }
  return BigInt(milliseconds) * 1000n;
}

function localClockMicroseconds(timeText) {
  const match = /^(\d{2}):(\d{2})(?::(\d{2}))?$/.exec(timeText || "");
  if (!match) throw new TypeError("timeText must use HH:mm[:ss]");
  const hour = Number(match[1]);
  const minute = Number(match[2]);
  const second = Number(match[3] || 0);
  if (hour > 23 || minute > 59 || second > 59) throw new RangeError("Invalid local clock time");
  return BigInt(hour * 3600 + minute * 60 + second) * 1000000n;
}

function wallDateTimeText(wallMicroseconds) {
  const milliseconds = Math.floor(Number(wallMicroseconds) / 1000);
  const iso = new Date(milliseconds).toISOString();
  return {dateText:iso.slice(0,10), timeText:iso.slice(11,19)};
}

function localIntervalsForPrecision({dateText,precision,timeText,uncertaintyMinutes,branch}) {
  const dayStart = localDateStartMicroseconds(dateText);
  const dayLength = 86400000000n;
  if (precision === "unknown" || (precision === "approximate" && (uncertaintyMinutes === "unknown" || uncertaintyMinutes === null))) {
    return [{start:dayStart,end:dayStart + dayLength}];
  }
  if (precision === "branch") {
    const ranges = BRANCH_INTERVALS_MINUTES[branch];
    if (!ranges) throw new RangeError("branch precision requires a valid earthly branch");
    return ranges.map(([start,end]) => ({
      start:dayStart + BigInt(start) * 60000000n,
      end:dayStart + BigInt(end) * 60000000n
    }));
  }
  if (precision === "approximate") {
    const minutes = Number(uncertaintyMinutes);
    if (!Number.isInteger(minutes) || minutes < 0) throw new RangeError("uncertaintyMinutes must be a non-negative integer or unknown");
    const center = dayStart + localClockMicroseconds(timeText);
    const error = BigInt(minutes) * 60000000n;
    return [{start:center - error,end:center + error + 1n}];
  }
  throw new RangeError("precision must be approximate, branch or unknown");
}

function findValidSample(interval, ianaTimezone, timezoneDatabase) {
  const midpoint = interval.start + (interval.end - interval.start) / 2n;
  const maxMinutes = Math.max(1, Math.floor(Number(interval.end - interval.start) / 60000000) + 1);
  const candidates = [midpoint];
  for (let offset = 1; offset <= maxMinutes; offset += 1) {
    const delta = BigInt(offset) * 60000000n;
    candidates.push(midpoint - delta, midpoint + delta);
  }
  const seen = new Set();
  for (const candidate of candidates) {
    if (candidate < interval.start || candidate >= interval.end || seen.has(candidate.toString())) continue;
    seen.add(candidate.toString());
    const local = wallDateTimeText(candidate);
    try {
      return localCivilToUtc({
        ...local,
        ianaTimezone,
        timezoneDatabase,
        fold:0
      });
    } catch {
      // A DST gap has no corresponding instant; try another wall-clock sample.
    }
  }
  return null;
}

export function yearMonthPillarsForPrecision({
  dateText,
  precision,
  timeText = "",
  uncertaintyMinutes = "unknown",
  branch = "",
  ianaTimezone,
  timezoneDatabase,
  solarTermEvents
}) {
  if (!timezoneDatabase || timezoneDatabase.schema_version !== "iana-tzdb-transition-table-v1") {
    throw new TypeError("A supported, versioned IANA timezone database is required");
  }
  const zoneRecord = timezoneDatabase.zones?.[ianaTimezone];
  if (!zoneRecord) throw new RangeError("Unknown IANA timezone in the pinned timezone database");
  const intervals = localIntervalsForPrecision({dateText,precision,timeText,uncertaintyMinutes,branch});
  const possiblePairs = [];
  const pairKeys = new Set();
  const boundaryMap = new Map();
  let validIntervalCount = 0;

  function addPair(instant) {
    const pair = yearMonthPillarsAt(instant, solarTermEvents);
    const key = pair.yearPillar + "|" + pair.monthPillar;
    if (!pairKeys.has(key)) {
      pairKeys.add(key);
      possiblePairs.push({year_pillar:pair.yearPillar,month_pillar:pair.monthPillar});
    }
  }

  intervals.forEach((interval, intervalIndex) => {
    let intervalHasEventSide = false;
    for (const event of solarTermEvents) {
      if (!JIE_TO_MONTH_BRANCH[event.term_name]) continue;
      const eventUtc = utcInstantToEpochMicroseconds(event.instant_utc);
      const beforeUtc = eventUtc - 1n;
      const beforeOffset = offsetAtUtcMilliseconds(Math.floor(Number(beforeUtc) / 1000), zoneRecord);
      const atOffset = offsetAtUtcMilliseconds(Math.floor(Number(eventUtc) / 1000), zoneRecord);
      const beforeLocal = beforeUtc + BigInt(beforeOffset) * 1000000n;
      const atLocal = eventUtc + BigInt(atOffset) * 1000000n;
      const includedSides = [];
      if (interval.start <= beforeLocal && beforeLocal < interval.end) {
        addPair(beforeUtc);
        includedSides.push("before");
        intervalHasEventSide = true;
      }
      if (interval.start <= atLocal && atLocal < interval.end) {
        addPair(eventUtc);
        includedSides.push("at");
        intervalHasEventSide = true;
      }
      if (includedSides.length) {
        const key = event.term_name + "|" + event.instant_utc;
        if (!boundaryMap.has(key)) {
          boundaryMap.set(key,{
            term_name:event.term_name,
            instant_utc:event.instant_utc,
            included_sides:[],
            interval_indices:[],
            local_before:wallDateTimeText(beforeLocal).dateText + "T" + wallDateTimeText(beforeLocal).timeText,
            local_at:wallDateTimeText(atLocal).dateText + "T" + wallDateTimeText(atLocal).timeText
          });
        }
        const record = boundaryMap.get(key);
        includedSides.forEach(side => { if (!record.included_sides.includes(side)) record.included_sides.push(side); });
        if (!record.interval_indices.includes(intervalIndex)) record.interval_indices.push(intervalIndex);
      }
    }
    if (intervalHasEventSide) {
      validIntervalCount += 1;
    } else {
      const sample = findValidSample(interval, ianaTimezone, timezoneDatabase);
      if (sample) {
        validIntervalCount += 1;
        addPair(sample.instantUtc);
      }
    }
  });

  const status = possiblePairs.length === 1 ? "determinate" : possiblePairs.length > 1 ? "ambiguous" : "no_valid_local_time";
  return {
    precision,
    branch,
    uncertainty_minutes:uncertaintyMinutes === "unknown" ? null : uncertaintyMinutes,
    iana_timezone:ianaTimezone,
    timezone_database_version:timezoneDatabase.tzdb_version,
    intervals_local:intervals.map(interval => ({
      start:wallDateTimeText(interval.start).dateText + "T" + wallDateTimeText(interval.start).timeText,
      end_exclusive:wallDateTimeText(interval.end).dateText + "T" + wallDateTimeText(interval.end).timeText
    })),
    possible_pairs:possiblePairs,
    jie_boundaries_in_interval:[...boundaryMap.values()],
    valid_interval_count:validIntervalCount,
    year_month_determinate:status === "determinate",
    status
  };
}
