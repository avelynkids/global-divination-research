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

export function hourBranchFromTime(timeText) {
  const match = /^(\d{2}):(\d{2})$/.exec(timeText || "");
  if (!match) throw new TypeError("timeText must use HH:mm");
  const hour = Number(match[1]);
  const minute = Number(match[2]);
  if (hour > 23 || minute > 59) throw new RangeError("Invalid local clock time");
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
  const [hours, minutes] = timeText.split(":").map(Number);
  const center = hours * 60 + minutes;
  const error = Number(uncertaintyValue);
  return center - error < 0 || center + error >= 1440;
}

export function approximateRangeCrossesHourBoundary(timeText, uncertaintyValue) {
  if (uncertaintyValue === "unknown") return true;
  const [hours, minutes] = timeText.split(":").map(Number);
  const center = hours * 60 + minutes;
  const error = Number(uncertaintyValue);
  const lower = center - error;
  const upper = center + error;
  const boundaries = [60,180,300,420,540,660,780,900,1020,1140,1260,1380,1440];
  return boundaries.some(boundary => lower <= boundary && boundary <= upper);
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
  const branchCrossesDayBoundary = precision === "branch" && branch === "子";
  const dayPillar = crossesMidnight || branchCrossesDayBoundary
    ? null
    : calculateDayPillar(dateText);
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
    crossesHourBoundary,
    branchCrossesDayBoundary
  };
}
