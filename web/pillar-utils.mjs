export const HEAVENLY_STEMS = Object.freeze(["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]);
export const EARTHLY_BRANCHES = Object.freeze(["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]);

const ZI_HOUR_START = Object.freeze({
  "甲":"甲", "己":"甲",
  "乙":"丙", "庚":"丙",
  "丙":"戊", "辛":"戊",
  "丁":"庚", "壬":"庚",
  "戊":"壬", "癸":"壬"
});

export function gregorianJdn(year, month, day) {
  if (![year, month, day].every(Number.isInteger)) throw new TypeError("year, month and day must be integers");
  if (year < 1801 || year > 2149) throw new RangeError("Supported Gregorian date range is 1801-01-01 through 2149-12-31");
  const check = new Date(Date.UTC(year, month - 1, day));
  if (check.getUTCFullYear() !== year || check.getUTCMonth() !== month - 1 || check.getUTCDate() !== day) {
    throw new RangeError("Invalid Gregorian date");
  }
  const a = Math.floor((14 - month) / 12);
  const y = year + 4800 - a;
  const m = month + 12 * a - 3;
  return day + Math.floor((153 * m + 2) / 5) + 365 * y +
    Math.floor(y / 4) - Math.floor(y / 100) + Math.floor(y / 400) - 32045;
}

export function calculateDayPillar(dateText) {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(dateText || "");
  if (!match) throw new TypeError("dateText must use YYYY-MM-DD");
  const [, year, month, day] = match.map((v, i) => i === 0 ? v : Number(v));
  const jdn = gregorianJdn(year, month, day);
  const sequence = ((jdn - 10) % 60 + 60) % 60 || 60;
  const index = sequence - 1;
  return HEAVENLY_STEMS[index % 10] + EARTHLY_BRANCHES[index % 12];
}

function parseClockMinutes(timeText) {
  const match = /^(\d{2}):(\d{2})(?::(\d{2}))?$/.exec(timeText || "");
  if (!match) throw new TypeError("timeText must use HH:mm[:ss]");
  const hour = Number(match[1]);
  const minute = Number(match[2]);
  const second = Number(match[3] || 0);
  if (hour > 23 || minute > 59 || second > 59) throw new RangeError("Invalid local clock time");
  return hour * 60 + minute + second / 60;
}

export function hourBranchFromTime(timeText) {
  const totalMinutes = parseClockMinutes(timeText);
  const hour = Math.floor(totalMinutes / 60);
  if (hour === 23 || hour === 0) return "子";
  return EARTHLY_BRANCHES[Math.floor((hour + 1) / 2) % 12];
}

export function calculateHourPillar(dayPillar, branch) {
  if (!dayPillar || !HEAVENLY_STEMS.includes(dayPillar[0]) || !EARTHLY_BRANCHES.includes(branch)) return null;
  const start = HEAVENLY_STEMS.indexOf(ZI_HOUR_START[dayPillar[0]]);
  const branchIndex = EARTHLY_BRANCHES.indexOf(branch);
  return HEAVENLY_STEMS[(start + branchIndex) % 10] + branch;
}

export function approximateRangeCrossesMidnight(timeText, uncertaintyValue) {
  if (uncertaintyValue === "unknown") return true;
  const center = parseClockMinutes(timeText);
  const error = Number(uncertaintyValue);
  return center - error < 0 || center + error >= 1440;
}

export function approximateRangeCrossesHourBoundary(timeText, uncertaintyValue) {
  if (uncertaintyValue === "unknown") return true;
  const center = parseClockMinutes(timeText);
  const error = Number(uncertaintyValue);
  const lower = center - error;
  const upper = center + error;
  const boundaries = [60,180,300,420,540,660,780,900,1020,1140,1260,1380,1440];
  return boundaries.some(boundary => lower < boundary && boundary <= upper);
}


export const JIE_TO_MONTH_BRANCH = Object.freeze({
  "立春":"寅", "驚蟄":"卯", "清明":"辰", "立夏":"巳",
  "芒種":"午", "小暑":"未", "立秋":"申", "白露":"酉",
  "寒露":"戌", "立冬":"亥", "大雪":"子", "小寒":"丑"
});
const YIN_MONTH_STEM_BY_YEAR_STEM = Object.freeze({
  "甲":"丙", "己":"丙", "乙":"戊", "庚":"戊",
  "丙":"庚", "辛":"庚", "丁":"壬", "壬":"壬",
  "戊":"甲", "癸":"甲"
});

export function sexagenaryYearPillar(gregorianYear) {
  if (!Number.isInteger(gregorianYear)) throw new TypeError("gregorianYear must be an integer");
  const index = ((gregorianYear - 1984) % 60 + 60) % 60;
  return HEAVENLY_STEMS[index % 10] + EARTHLY_BRANCHES[index % 12];
}

export function monthPillarForYearStemAndBranch(yearStem, monthBranch) {
  if (!HEAVENLY_STEMS.includes(yearStem)) throw new RangeError("Invalid year stem");
  if (!EARTHLY_BRANCHES.includes(monthBranch)) throw new RangeError("Invalid month branch");
  const yinStem = YIN_MONTH_STEM_BY_YEAR_STEM[yearStem];
  const offset = (EARTHLY_BRANCHES.indexOf(monthBranch) - EARTHLY_BRANCHES.indexOf("寅") + 12) % 12;
  return HEAVENLY_STEMS[(HEAVENLY_STEMS.indexOf(yinStem) + offset) % 10] + monthBranch;
}

export function utcInstantToEpochMicroseconds(value) {
  if (typeof value === "bigint") return value;
  if (value instanceof Date) {
    const milliseconds = value.getTime();
    if (!Number.isFinite(milliseconds)) throw new TypeError("instantUtc must be a valid UTC instant");
    return BigInt(milliseconds) * 1000n;
  }
  const match = /^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})$/.exec(value || "");
  if (!match) throw new TypeError("instantUtc must be an ISO-8601 UTC instant");
  const milliseconds = Date.parse(match[1] + match[3]);
  if (!Number.isFinite(milliseconds)) throw new TypeError("instantUtc must be a valid UTC instant");
  const fraction = (match[2] || "").padEnd(6, "0").slice(0, 6);
  return BigInt(milliseconds) * 1000n + BigInt(fraction || "0");
}

export function yearMonthPillarsAt(instantUtc, solarTermEvents) {
  const target = utcInstantToEpochMicroseconds(instantUtc);
  if (!Array.isArray(solarTermEvents)) throw new TypeError("solarTermEvents must be an array");
  let precedingLichun = null;
  let precedingJie = null;
  for (const event of solarTermEvents) {
    let eventTime;
    try { eventTime = utcInstantToEpochMicroseconds(event.instant_utc); }
    catch { continue; }
    if (eventTime > target) continue;
    if (event.term_name === "立春" && (!precedingLichun || eventTime > precedingLichun.time)) {
      precedingLichun = {event, time:eventTime};
    }
    if (Object.prototype.hasOwnProperty.call(JIE_TO_MONTH_BRANCH, event.term_name) &&
        (!precedingJie || eventTime > precedingJie.time)) {
      precedingJie = {event, time:eventTime};
    }
  }
  if (!precedingLichun) throw new RangeError("Solar-term data does not include the preceding 立春");
  if (!precedingJie) throw new RangeError("Solar-term data does not include the preceding month-boundary 節");
  const cycleYear = new Date(Number(precedingLichun.time / 1000n)).getUTCFullYear();
  const yearPillar = sexagenaryYearPillar(cycleYear);
  const monthBranch = JIE_TO_MONTH_BRANCH[precedingJie.event.term_name];
  const monthPillar = monthPillarForYearStemAndBranch(yearPillar[0], monthBranch);
  return {
    yearPillar,
    monthPillar,
    yearBoundaryTerm:"立春",
    monthBoundaryTerm:precedingJie.event.term_name,
    yearBoundaryUtc:precedingLichun.event.instant_utc,
    monthBoundaryUtc:precedingJie.event.instant_utc
  };
}

export function resolveDayHour({
  dateText,
  precision,
  timeText = "",
  uncertaintyValue = "30",
  branch = ""
}) {
  const crossesMidnight = precision === "approximate" &&
    approximateRangeCrossesMidnight(timeText, uncertaintyValue);
  const crossesHourBoundary = precision === "approximate" &&
    approximateRangeCrossesHourBoundary(timeText, uncertaintyValue);
  // With a known local civil date and zi_zheng (midnight) day boundary,
  // both possible clock-time portions of the Zi branch belong to that date.
  const dayPillar = crossesMidnight ? null : calculateDayPillar(dateText);
  let hourBranch = null;
  if (precision === "branch") hourBranch = branch;
  else if (precision === "exact" || precision === "approximate") hourBranch = hourBranchFromTime(timeText);
  const hourPillar = dayPillar && !crossesHourBoundary && precision !== "unknown"
    ? calculateHourPillar(dayPillar, hourBranch)
    : null;
  return {
    dayPillar,
    hourPillar,
    hourBranch,
    crossesMidnight,
    crossesHourBoundary
  };
}
