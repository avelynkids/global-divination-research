"""Integrated day/hour pillar calculation for normalized local civil birth data."""
from datetime import date, datetime, time

from engine.day_boundary import effective_day_date
from engine.hour_pillar import BRANCHES, branch_for_local_time, hour_pillar, hour_pillar_for_time
from engine.sexagenary_day import sexagenary_day


def calculate_day_hour_pillars(
    birth_date: date,
    local_time: time,
    day_boundary_rule: str = "zi_zheng",
) -> dict[str, str]:
    """Calculate day and hour pillars after applying the selected day boundary.

    The caller must supply the birthplace's already-normalized local civil
    date/time. Timezone conversion and uncertainty interval analysis are out
    of scope for this function.
    """
    effective_date = effective_day_date(birth_date, local_time, day_boundary_rule)
    day = sexagenary_day(effective_date)
    hour = hour_pillar_for_time(day[0], local_time)
    return {
        "effective_date": effective_date.isoformat(),
        "day_pillar": day,
        "hour_pillar": hour,
    }


def approximate_range_crosses_midnight(local_time: time, uncertainty_minutes: int | None) -> bool:
    """Return whether a symmetric local-clock uncertainty interval includes next/previous date."""
    if not isinstance(local_time, time) or local_time.tzinfo is not None:
        raise TypeError("local_time must be a naive datetime.time")
    if uncertainty_minutes is None:
        return True
    if not isinstance(uncertainty_minutes, int) or isinstance(uncertainty_minutes, bool) or uncertainty_minutes < 0:
        raise ValueError("uncertainty_minutes must be a non-negative integer or None")
    center = local_time.hour * 60 + local_time.minute + local_time.second / 60 + local_time.microsecond / 60_000_000
    return center - uncertainty_minutes < 0 or center + uncertainty_minutes >= 1440


def approximate_range_crosses_hour_boundary(local_time: time, uncertainty_minutes: int | None) -> bool:
    """Return whether the uncertainty interval reaches across a two-hour branch boundary."""
    if not isinstance(local_time, time) or local_time.tzinfo is not None:
        raise TypeError("local_time must be a naive datetime.time")
    if uncertainty_minutes is None:
        return True
    if not isinstance(uncertainty_minutes, int) or isinstance(uncertainty_minutes, bool) or uncertainty_minutes < 0:
        raise ValueError("uncertainty_minutes must be a non-negative integer or None")
    center = local_time.hour * 60 + local_time.minute + local_time.second / 60 + local_time.microsecond / 60_000_000
    lower = center - uncertainty_minutes
    upper = center + uncertainty_minutes
    boundaries = (60, 180, 300, 420, 540, 660, 780, 900, 1020, 1140, 1260, 1380, 1440)
    return any(lower < boundary <= upper for boundary in boundaries)


def resolve_day_hour_precision(
    birth_date: date,
    precision: str,
    local_time: time | None = None,
    uncertainty_minutes: int | None = 30,
    branch: str | None = None,
    day_boundary_rule: str = "zi_zheng",
) -> dict:
    """Resolve only day/hour pillars justified by the supplied birth-time precision.

    This uncertainty helper intentionally supports zi_zheng only. The separate
    exact-time calculate_day_hour_pillars function continues to support zi_chu.
    """
    if day_boundary_rule != "zi_zheng":
        raise ValueError("Precision-aware interval resolution currently requires zi_zheng")
    if not isinstance(birth_date, date) or isinstance(birth_date, datetime):
        raise TypeError("birth_date must be datetime.date")
    if precision not in ("exact", "approximate", "branch", "unknown"):
        raise ValueError("precision must be exact, approximate, branch or unknown")

    crosses_midnight = False
    crosses_hour_boundary = False
    hour_branch_value = None
    if precision in ("exact", "approximate"):
        if not isinstance(local_time, time) or local_time.tzinfo is not None:
            raise TypeError("exact/approximate precision requires a naive local_time")
        hour_branch_value = branch_for_local_time(local_time)
        if precision == "approximate":
            crosses_midnight = approximate_range_crosses_midnight(local_time, uncertainty_minutes)
            crosses_hour_boundary = approximate_range_crosses_hour_boundary(local_time, uncertainty_minutes)
    elif precision == "branch":
        if branch not in BRANCHES:
            raise ValueError("branch precision requires a valid earthly branch")
        hour_branch_value = branch

    day_pillar = None if crosses_midnight else sexagenary_day(birth_date)
    hour_value = None
    if day_pillar is not None and hour_branch_value is not None and not crosses_hour_boundary and precision != "unknown":
        hour_value = hour_pillar(day_pillar[0], hour_branch_value)
    return {
        "day_pillar": day_pillar,
        "hour_pillar": hour_value,
        "hour_branch": hour_branch_value,
        "crosses_midnight": crosses_midnight,
        "crosses_hour_boundary": crosses_hour_boundary,
    }
