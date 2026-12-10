"""Possible year/month pillars across uncertain local birth-time intervals."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from engine.birth_time import local_birth_datetime_to_utc, timezone_database_version
from engine.calendar_pillars import JIE_TO_MONTH_BRANCH, year_month_pillars_at
from engine.hour_pillar import BRANCHES


_BRANCH_INTERVALS = {
    "子": ((0, 60), (1380, 1440)),
    "丑": ((60, 180),),
    "寅": ((180, 300),),
    "卯": ((300, 420),),
    "辰": ((420, 540),),
    "巳": ((540, 660),),
    "午": ((660, 780),),
    "未": ((780, 900),),
    "申": ((900, 1020),),
    "酉": ((1020, 1140),),
    "戌": ((1140, 1260),),
    "亥": ((1260, 1380),),
}


def _local_intervals(
    birth_date: date,
    precision: str,
    local_time: time | None,
    uncertainty_minutes: int | None,
    branch: str | None,
) -> list[tuple[datetime, datetime]]:
    midnight = datetime.combine(birth_date, time.min)
    if precision == "unknown" or (precision == "approximate" and uncertainty_minutes is None):
        return [(midnight, midnight + timedelta(days=1))]
    if precision == "branch":
        if branch not in BRANCHES:
            raise ValueError("branch precision requires a valid earthly branch")
        return [
            (midnight + timedelta(minutes=start), midnight + timedelta(minutes=end))
            for start, end in _BRANCH_INTERVALS[branch]
        ]
    if precision == "approximate":
        if not isinstance(local_time, time) or local_time.tzinfo is not None:
            raise TypeError("approximate precision requires a naive local_time")
        if not isinstance(uncertainty_minutes, int) or isinstance(uncertainty_minutes, bool) or uncertainty_minutes < 0:
            raise ValueError("uncertainty_minutes must be a non-negative integer or None")
        center = datetime.combine(birth_date, local_time)
        start = center - timedelta(minutes=uncertainty_minutes)
        end = center + timedelta(minutes=uncertainty_minutes, microseconds=1)
        return [(start, end)]
    raise ValueError("precision must be approximate, branch or unknown")


def _valid_sample_utc(
    start: datetime,
    end: datetime,
    iana_timezone: str,
) -> datetime | None:
    midpoint = start + (end - start) / 2
    candidates = [midpoint]
    max_minutes = max(1, int((end - start).total_seconds() // 60) + 1)
    for offset in range(1, max_minutes + 1):
        candidates.extend((midpoint - timedelta(minutes=offset), midpoint + timedelta(minutes=offset)))
    seen = set()
    for candidate in candidates:
        if candidate in seen or not start <= candidate < end:
            continue
        seen.add(candidate)
        try:
            return local_birth_datetime_to_utc(
                candidate.date(),
                candidate.time(),
                iana_timezone,
                fold=0,
            )
        except ValueError:
            continue
    return None


def year_month_pillars_for_precision(
    birth_date: date,
    precision: str,
    solar_term_events,
    iana_timezone: str,
    local_time: time | None = None,
    uncertainty_minutes: int | None = None,
    branch: str | None = None,
) -> dict:
    """Return all year/month pillar pairs possible within the supplied local-time interval.

    Intervals are local civil-time intervals. Jie events are converted from UTC
    through the selected IANA zone. The event's before/at sides are tested
    separately so DST folds/gaps and interval endpoints are not silently merged.
    """
    if not isinstance(birth_date, date) or isinstance(birth_date, datetime):
        raise TypeError("birth_date must be datetime.date")
    if precision not in ("approximate", "branch", "unknown"):
        raise ValueError("precision must be approximate, branch or unknown")
    try:
        zone = ZoneInfo(iana_timezone)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"Unknown IANA timezone: {iana_timezone!r}") from exc

    intervals = _local_intervals(birth_date, precision, local_time, uncertainty_minutes, branch)
    events = list(solar_term_events)
    jie_events = [event for event in events if event.term_name in JIE_TO_MONTH_BRANCH]
    possible_pairs: list[dict[str, str]] = []
    pair_keys = set()
    boundary_map: dict[tuple[str, str], dict] = {}
    valid_interval_count = 0

    def add_pair(instant_utc: datetime) -> None:
        pair = year_month_pillars_at(instant_utc, events)
        key = (pair.year_pillar, pair.month_pillar)
        if key not in pair_keys:
            pair_keys.add(key)
            possible_pairs.append({"year_pillar": pair.year_pillar, "month_pillar": pair.month_pillar})

    for interval_index, (start, end) in enumerate(intervals):
        interval_has_event_side = False
        for event in jie_events:
            before = event.instant_utc - timedelta(microseconds=1)
            after = event.instant_utc
            before_local = before.astimezone(zone).replace(tzinfo=None)
            after_local = after.astimezone(zone).replace(tzinfo=None)
            included_sides = []
            if start <= before_local < end:
                add_pair(before)
                included_sides.append("before")
                interval_has_event_side = True
            if start <= after_local < end:
                add_pair(after)
                included_sides.append("at")
                interval_has_event_side = True
            if included_sides:
                key = (event.term_name, event.instant_utc.isoformat())
                record = boundary_map.setdefault(key, {
                    "term_name": event.term_name,
                    "instant_utc": event.instant_utc.isoformat(),
                    "included_sides": [],
                    "interval_indices": [],
                    "local_before": before_local.isoformat(),
                    "local_at": after_local.isoformat(),
                })
                for side in included_sides:
                    if side not in record["included_sides"]:
                        record["included_sides"].append(side)
                if interval_index not in record["interval_indices"]:
                    record["interval_indices"].append(interval_index)

        if interval_has_event_side:
            valid_interval_count += 1
        if not interval_has_event_side:
            sample_utc = _valid_sample_utc(start, end, iana_timezone)
            if sample_utc is not None:
                valid_interval_count += 1
                add_pair(sample_utc)

    status = "determinate" if len(possible_pairs) == 1 else "ambiguous" if possible_pairs else "no_valid_local_time"
    return {
        "precision": precision,
        "branch": branch,
        "uncertainty_minutes": uncertainty_minutes,
        "iana_timezone": iana_timezone,
        "timezone_database_version": timezone_database_version(),
        "intervals_local": [
            {"start": start.isoformat(), "end_exclusive": end.isoformat()}
            for start, end in intervals
        ],
        "possible_pairs": possible_pairs,
        "jie_boundaries_in_interval": list(boundary_map.values()),
        "valid_interval_count": valid_interval_count,
        "year_month_determinate": status == "determinate",
        "status": status,
    }
