function parseLocalDateTime(dateText, timeText) {
  const dateMatch = /^(\d{4})-(\d{2})-(\d{2})$/.exec(dateText || "");
  const timeMatch = /^(\d{2}):(\d{2})(?::(\d{2}))?$/.exec(timeText || "");
  if (!dateMatch || !timeMatch) throw new TypeError("Local date/time must use YYYY-MM-DD and HH:mm[:ss]");
  const year = Number(dateMatch[1]);
  const month = Number(dateMatch[2]);
  const day = Number(dateMatch[3]);
  const hour = Number(timeMatch[1]);
  const minute = Number(timeMatch[2]);
  const second = Number(timeMatch[3] || 0);
  if (year < 1969 || year > 2027) throw new RangeError("Supported local-time conversion coverage is 1969-2027");
  if (hour > 23 || minute > 59 || second > 59) throw new RangeError("Invalid local clock time");
  const wallMilliseconds = Date.UTC(year, month - 1, day, hour, minute, second);
  const check = new Date(wallMilliseconds);
  if (check.getUTCFullYear() !== year || check.getUTCMonth() !== month - 1 ||
      check.getUTCDate() !== day || check.getUTCHours() !== hour ||
      check.getUTCMinutes() !== minute || check.getUTCSeconds() !== second) {
    throw new RangeError("Invalid Gregorian local date/time");
  }
  return {year, month, day, hour, minute, second, wallMilliseconds};
}

export function offsetAtUtcMilliseconds(utcMilliseconds, zoneRecord) {
  const epochSeconds = Math.floor(utcMilliseconds / 1000);
  const transitions = zoneRecord.transitions;
  let low = 0;
  let high = transitions.length;
  while (low < high) {
    const middle = Math.floor((low + high) / 2);
    if (transitions[middle][0] <= epochSeconds) low = middle + 1;
    else high = middle;
  }
  return low === 0 ? zoneRecord.initial_offset_seconds : transitions[low - 1][1];
}

export function localCivilToUtc({
  dateText,
  timeText,
  ianaTimezone,
  timezoneDatabase,
  fold = null
}) {
  if (!timezoneDatabase || timezoneDatabase.schema_version !== "iana-tzdb-transition-table-v1") {
    throw new TypeError("A supported, versioned IANA timezone database is required");
  }
  if (fold !== null && fold !== 0 && fold !== 1) throw new RangeError("fold must be null, 0 or 1");
  const zoneRecord = timezoneDatabase.zones?.[ianaTimezone];
  if (!zoneRecord) throw new RangeError("Unknown IANA timezone in the pinned timezone database");
  const local = parseLocalDateTime(dateText, timeText);
  const rangeStart = Date.parse(timezoneDatabase.utc_coverage.start);
  const rangeEnd = Date.parse(timezoneDatabase.utc_coverage.end_exclusive);
  if (!Number.isFinite(rangeStart) || !Number.isFinite(rangeEnd)) {
    throw new TypeError("Timezone database coverage metadata is invalid");
  }

  const possibleOffsets = new Set([zoneRecord.initial_offset_seconds]);
  for (const transition of zoneRecord.transitions) possibleOffsets.add(transition[1]);
  const candidates = [];
  for (const offsetSeconds of possibleOffsets) {
    const candidate = local.wallMilliseconds - offsetSeconds * 1000;
    if (candidate < rangeStart || candidate >= rangeEnd) continue;
    if (offsetAtUtcMilliseconds(candidate, zoneRecord) !== offsetSeconds) continue;
    if (candidate + offsetSeconds * 1000 !== local.wallMilliseconds) continue;
    if (!candidates.some(item => item.utcMilliseconds === candidate)) {
      candidates.push({utcMilliseconds:candidate, offsetSeconds});
    }
  }
  candidates.sort((a,b) => a.utcMilliseconds - b.utcMilliseconds);
  if (candidates.length === 0) {
    throw new RangeError("This local birth time does not exist because of a timezone clock change");
  }
  if (candidates.length > 2) {
    throw new RangeError("This local birth time maps to more than two UTC instants; manual review is required");
  }
  if (candidates.length === 2 && fold === null) {
    throw new RangeError("This local birth time is ambiguous; explicitly choose fold=0 or fold=1");
  }
  const selectedIndex = candidates.length === 2 ? fold : 0;
  const selected = candidates[selectedIndex];
  return {
    instantUtc: new Date(selected.utcMilliseconds).toISOString(),
    utcOffsetSeconds: selected.offsetSeconds,
    fold: selectedIndex,
    timezone: ianaTimezone,
    timezoneDatabaseVersion: timezoneDatabase.tzdb_version
  };
}
