"""Day-boundary policy helpers for BaZi date assignment.

Inputs must already be normalized to local civil date/time.
This module does not convert timezones or calculate a sexagenary day.
"""
from datetime import date, datetime, time, timedelta
from typing import Literal

DayBoundaryRule = Literal["zi_zheng", "zi_chu"]


def effective_day_date(
    birth_date: date,
    birth_time: time,
    rule: DayBoundaryRule = "zi_zheng",
) -> date:
    """Return the civil date assigned to the birth's sexagenary day.

    zi_zheng: the day changes at 00:00; 23:00 remains on birth_date.
    zi_chu: the day changes at 23:00; 23:00 is assigned to the next date.
    """
    if not isinstance(birth_date, date) or isinstance(birth_date, datetime):
        raise TypeError("birth_date must be datetime.date")
    if not isinstance(birth_time, time):
        raise TypeError("birth_time must be datetime.time")
    if rule not in ("zi_zheng", "zi_chu"):
        raise ValueError(f"Unsupported day-boundary rule: {rule!r}")
    if rule == "zi_chu" and birth_time >= time(23, 0):
        return birth_date + timedelta(days=1)
    return birth_date


def hour_branch(birth_time: time) -> str:
    """Return the earthly branch for a local clock time.

    Zi hour spans 23:00 through 00:59. This does not calculate day/hour stems.
    """
    if not isinstance(birth_time, time):
        raise TypeError("birth_time must be datetime.time")
    hour = birth_time.hour
    if hour == 23 or hour == 0:
        return "子"
    return ("丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥")[(hour - 1) // 2]
