"""Strict conversion from local civil birth time to UTC using IANA zones."""
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def local_birth_datetime_to_utc(birth_date, birth_time, iana_timezone, fold=None):
    if not isinstance(birth_date, date) or isinstance(birth_date, datetime):
        raise TypeError("birth_date must be datetime.date")
    if not isinstance(birth_time, time) or birth_time.tzinfo is not None:
        raise TypeError("birth_time must be a naive datetime.time")
    if fold not in (None, 0, 1):
        raise ValueError("fold must be None, 0, or 1")
    try:
        zone = ZoneInfo(iana_timezone)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"Unknown IANA timezone: {iana_timezone!r}") from exc

    local_naive = datetime.combine(birth_date, birth_time)
    candidates = []
    for candidate_fold in (0, 1):
        local_aware = local_naive.replace(tzinfo=zone, fold=candidate_fold)
        utc_value = local_aware.astimezone(timezone.utc)
        round_trip = utc_value.astimezone(zone).replace(tzinfo=None)
        if round_trip == local_naive:
            candidates.append((candidate_fold, utc_value, local_aware.utcoffset()))
    offsets = {offset for _, _, offset in candidates}
    if not candidates:
        raise ValueError("This local birth time does not exist because of a timezone clock change")
    if len(offsets) > 1:
        if fold is None:
            raise ValueError("This local birth time is ambiguous; explicitly choose fold=0 or fold=1")
        for candidate_fold, utc_value, _ in candidates:
            if candidate_fold == fold:
                return utc_value
        raise ValueError("Requested fold is not valid for this local time")
    return candidates[0][1]
