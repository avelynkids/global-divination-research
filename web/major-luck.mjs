import { HEAVENLY_STEMS, EARTHLY_BRANCHES, JIE_TO_MONTH_BRANCH, utcInstantToEpochMicroseconds } from "./pillar-utils.mjs";

export const MAJOR_LUCK_RULE_VERSION = "sanming-tonghui-yuanhai-jie-interval-v0.1.0";
export const MAJOR_LUCK_STATUS = "traditional_reference_candidate";

const SEXAGENARY_CYCLE = Object.freeze(Array.from({length:60},(_,index) =>
  HEAVENLY_STEMS[index % 10] + EARTHLY_BRANCHES[index % 12]
));
const MICROSECONDS_PER_SECOND = 1000000n;
const MICROSECONDS_PER_MINUTE = 60n * MICROSECONDS_PER_SECOND;
const MICROSECONDS_PER_HOUR = 60n * MICROSECONDS_PER_MINUTE;
const MICROSECONDS_PER_DAY = 24n * MICROSECONDS_PER_HOUR;
const AGE_YEAR_MICROSECONDS = 360n * MICROSECONDS_PER_DAY;
const AGE_MONTH_MICROSECONDS = 30n * MICROSECONDS_PER_DAY;

/**
 * Traditional direction rule: yang-year male / yin-year female forward;
 * yin-year male / yang-year female backward.
 * The sex field is the traditional binary input used by this rule, not a
 * statement about gender identity.
 */
export function determineMajorLuckDirection({yearPillar, sex}) {
  if (typeof yearPillar !== "string" || !/^[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]$/.test(yearPillar)) {
    throw new RangeError("A known valid year pillar is required");
  }
  if (sex !== "male" && sex !== "female") {
    return {status:"unavailable",direction:null,reason:"traditional_sex_input_missing"};
  }
  const yangYear = HEAVENLY_STEMS.indexOf(yearPillar[0]) % 2 === 0;
  const forward = (yangYear && sex === "male") || (!yangYear && sex === "female");
  return {
    status:"candidate",
    direction:forward ? "forward" : "backward",
    year_stem_polarity:yangYear ? "yang" : "yin",
    sex_input:sex,
    rule_version:MAJOR_LUCK_RULE_VERSION
  };
}

/** Return the eight ten-year luck pillars following the natal month pillar. */
export function calculateMajorLuckPillars({monthPillar,direction,count=8}) {
  if (!SEXAGENARY_CYCLE.includes(monthPillar)) throw new RangeError("A valid month pillar is required");
  if (direction !== "forward" && direction !== "backward") throw new RangeError("direction must be forward or backward");
  if (!Number.isInteger(count) || count < 1 || count > 12) throw new RangeError("count must be an integer from 1 to 12");
  const monthIndex = SEXAGENARY_CYCLE.indexOf(monthPillar);
  const step = direction === "forward" ? 1 : -1;
  return Array.from({length:count},(_,index) => ({
    sequence:index+1,
    pillar:SEXAGENARY_CYCLE[(monthIndex + step * (index+1) + 60) % 60],
    duration_years:10,
    status:"candidate"
  }));
}

/**
 * Convert the exact birth-to-Jie interval using the explicit traditional
 * 360-day convention: 3 elapsed days = 1 age-year; 1 elapsed day = 4 age-months;
 * 1 elapsed double-hour (2 hours) = 10 age-days.
 *
 * This produces an age decomposition only. It deliberately does not invent
 * a Gregorian交運 timestamp, because adding traditional 30-day months to a
 * modern civil calendar requires a separately selected convention.
 */
export function convertJieIntervalToStartAge(intervalMicroseconds) {
  if (typeof intervalMicroseconds !== "bigint" || intervalMicroseconds < 0n) {
    throw new TypeError("intervalMicroseconds must be a non-negative BigInt");
  }
  const equivalentAgeMicroseconds = intervalMicroseconds * 120n;
  let remainder = equivalentAgeMicroseconds;
  const years = remainder / AGE_YEAR_MICROSECONDS;
  remainder %= AGE_YEAR_MICROSECONDS;
  const months = remainder / AGE_MONTH_MICROSECONDS;
  remainder %= AGE_MONTH_MICROSECONDS;
  const days = remainder / MICROSECONDS_PER_DAY;
  remainder %= MICROSECONDS_PER_DAY;
  const hours = remainder / MICROSECONDS_PER_HOUR;
  remainder %= MICROSECONDS_PER_HOUR;
  const minutes = remainder / MICROSECONDS_PER_MINUTE;
  remainder %= MICROSECONDS_PER_MINUTE;
  const seconds = remainder / MICROSECONDS_PER_SECOND;
  const microseconds = remainder % MICROSECONDS_PER_SECOND;
  return {
    conversion:"3_elapsed_days_per_year;1_elapsed_day_per_4_months;2_elapsed_hours_per_10_days",
    age_calendar_basis:"360_day_year;30_day_month",
    years:Number(years),
    months:Number(months),
    days:Number(days),
    hours:Number(hours),
    minutes:Number(minutes),
    seconds:Number(seconds),
    microseconds:Number(microseconds),
    equivalent_age_microseconds:equivalentAgeMicroseconds.toString(),
    input_interval_microseconds:intervalMicroseconds.toString()
  };
}

/** Find the adjacent 12 Jie event, excluding 中氣, in the selected direction. */
export function findAdjacentJie({birthTimeUtc,solarTermEvents,direction}) {
  if (direction !== "forward" && direction !== "backward") throw new RangeError("direction must be forward or backward");
  if (!Array.isArray(solarTermEvents)) throw new TypeError("solarTermEvents must be an array");
  const birth = utcInstantToEpochMicroseconds(birthTimeUtc);
  const candidates = [];
  for (const event of solarTermEvents) {
    if (!Object.prototype.hasOwnProperty.call(JIE_TO_MONTH_BRANCH,event.term_name)) continue;
    const instant = utcInstantToEpochMicroseconds(event.instant_utc);
    if (direction === "forward" ? instant > birth : instant <= birth) {
      candidates.push({event,instant});
    }
  }
  if (!candidates.length) return {status:"unavailable",reason:"adjacent_jie_outside_dataset_range"};
  candidates.sort((a,b)=>a.instant < b.instant ? -1 : a.instant > b.instant ? 1 : 0);
  const selected = direction === "forward" ? candidates[0] : candidates[candidates.length-1];
  const interval = direction === "forward" ? selected.instant-birth : birth-selected.instant;
  return {
    status:"candidate",
    direction,
    term_name:selected.event.term_name,
    instant_utc:selected.event.instant_utc,
    interval_microseconds:interval.toString(),
    interval_days:Number(interval) / Number(MICROSECONDS_PER_DAY)
  };
}

/** Full candidate major-luck calculation for a unique year/month pillar and exact birth instant. */
export function calculateMajorLuck({yearPillar,monthPillar,sex,birthTimeUtc,solarTermEvents,count=8}) {
  const direction = determineMajorLuckDirection({yearPillar,sex});
  if (direction.status !== "candidate") {
    return {status:"partial",rule_version:MAJOR_LUCK_RULE_VERSION,direction,major_luck_pillars:[],start_age:null,adjacent_jie:null};
  }
  const pillars = calculateMajorLuckPillars({monthPillar,direction:direction.direction,count});
  if (!birthTimeUtc) {
    return {status:"partial",rule_version:MAJOR_LUCK_RULE_VERSION,direction,major_luck_pillars:pillars,start_age:null,adjacent_jie:null,reason:"exact_birth_instant_required_for_start_age"};
  }
  const adjacentJie = findAdjacentJie({birthTimeUtc,solarTermEvents,direction:direction.direction});
  if (adjacentJie.status !== "candidate") {
    return {status:"partial",rule_version:MAJOR_LUCK_RULE_VERSION,direction,major_luck_pillars:pillars,start_age:null,adjacent_jie:adjacentJie};
  }
  const startAge = convertJieIntervalToStartAge(BigInt(adjacentJie.interval_microseconds));
  return {
    status:"candidate",
    rule_version:MAJOR_LUCK_RULE_VERSION,
    direction,
    month_pillar:monthPillar,
    major_luck_pillars:pillars,
    adjacent_jie:adjacentJie,
    start_age:startAge,
    gregorian_start_date_status:"not_calculated_calendar_addition_convention_not_selected"
  };
}
