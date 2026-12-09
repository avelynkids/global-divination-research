"""Integrated day/hour pillar calculation for normalized local civil birth data."""
from datetime import date, time

from engine.day_boundary import effective_day_date
from engine.hour_pillar import hour_pillar_for_time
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
