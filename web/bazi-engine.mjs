import { localCivilToUtc } from "./timezone-utils.mjs";
import { resolveDayHour, yearMonthPillarsAt } from "./pillar-utils.mjs";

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
    dayBoundaryRule,
    calculationStatus:"candidate_partial_validation_not_full_year_acceptance"
  };
}
