"""Strict conversion from local civil birth time to UTC using IANA zones."""
from datetime import date, datetime, time, timezone
from pathlib import Path
from zoneinfo import TZPATH, ZoneInfo, ZoneInfoNotFoundError


def timezone_database_version() -> str:
    """Return the version of the timezone source actually preferred by ZoneInfo.

    ZoneInfo searches TZPATH before the Python tzdata package, so inspect
    system tzdata first and only fall back to the package when no system
    version marker is available.
    """
    for base in TZPATH:
        version_file = Path(base) / "tzdata.zi"
        if version_file.is_file():
            with version_file.open(encoding="utf-8") as handle:
                first_line = handle.readline().strip()
            if first_line.startswith("# version "):
                return first_line.removeprefix("# version ")
    try:
        import tzdata
        return f"tzdata-{tzdata.__version__}"
    except ImportError:
        return "system-tzdb-version-unknown"


def local_birth_datetime_to_utc(
    birth_date: date,
    birth_time: time,
    iana_timezone: str,
    fold: int | None = None,
) -> datetime:
    """Convert local civil date/time to UTC, rejecting DST gaps/folds by default.

    fold=0 selects the earlier occurrence and fold=1 the later occurrence
    when a local clock time happens twice during a daylight-saving rollback.
    Nonexistent local times during a forward clock jump are always rejected.
    """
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
    unique_offsets = {offset for _, _, offset in candidates}
    if not candidates:
        raise ValueError("This local birth time does not exist because of a timezone clock change")
    if len(unique_offsets) > 1:
        if fold is None:
            raise ValueError("This local birth time is ambiguous; explicitly choose fold=0 or fold=1")
        for candidate_fold, utc_value, _ in candidates:
            if candidate_fold == fold:
                return utc_value
        raise ValueError("Requested fold is not valid for this local time")
    return candidates[0][1]
