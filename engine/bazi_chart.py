"""Four-pillar integration for exact, timezone-resolved birth times."""
from datetime import date, time
from zoneinfo import ZoneInfo

from engine.birth_time import local_birth_datetime_to_utc, timezone_database_version
from engine.calendar_pillars import year_month_pillars_at
from engine.day_boundary import effective_day_date
from engine.hour_pillar import hour_pillar_for_time
from engine.sexagenary_day import sexagenary_day


def calculate_four_pillars(
    birth_date: date,
    local_time: time,
    iana_timezone: str,
    solar_term_events,
    day_boundary_rule: str = "zi_zheng",
    fold: int | None = None,
) -> dict[str, str | int]:
    """Calculate four pillars for a known local civil birth time.

    Does not guess uncertain birth times, apply true solar time, or geocode a
    birthplace. The caller selects the IANA timezone and explicitly resolves
    an ambiguous daylight-saving time with fold.
    """
    utc_instant = local_birth_datetime_to_utc(
        birth_date, local_time, iana_timezone, fold=fold
    )
    local_aware = utc_instant.astimezone(ZoneInfo(iana_timezone))
    year_month = year_month_pillars_at(utc_instant, solar_term_events)
    effective_date = effective_day_date(
        birth_date, local_time, day_boundary_rule
    )
    day_pillar = sexagenary_day(effective_date)
    hour_pillar = hour_pillar_for_time(day_pillar[0], local_time)

    return {
        "year_pillar": year_month.year_pillar,
        "month_pillar": year_month.month_pillar,
        "day_pillar": day_pillar,
        "hour_pillar": hour_pillar,
        "birth_instant_utc": utc_instant.isoformat(),
        "effective_day_date": effective_date.isoformat(),
        "year_boundary_utc": year_month.year_boundary_utc,
        "month_boundary_utc": year_month.month_boundary_utc,
        "day_boundary_rule": day_boundary_rule,
        "timezone": iana_timezone,
        "timezone_database_version": timezone_database_version(),
        "utc_offset_seconds": int(local_aware.utcoffset().total_seconds()),
        "timezone_fold": local_aware.fold,
        "calculation_status": "candidate_unvalidated_until_DE442s_official_crosscheck",
    }
