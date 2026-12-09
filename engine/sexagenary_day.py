"""Sexagenary day calculation from a Gregorian civil date.

The input date must already be resolved under the selected day-boundary
and birthplace civil-time policy.
"""
from datetime import date, datetime

HEAVENLY_STEMS = ("甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸")
EARTHLY_BRANCHES = ("子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥")


def gregorian_jdn(value: date) -> int:
    """Return the integer Julian Day Number for a Gregorian calendar date."""
    if not isinstance(value, date) or isinstance(value, datetime):
        raise TypeError("value must be datetime.date")
    if not 1801 <= value.year <= 2149:
        raise ValueError("Supported Gregorian date range is 1801-01-01 through 2149-12-31")

    a = (14 - value.month) // 12
    y = value.year + 4800 - a
    m = value.month + 12 * a - 3
    return (
        value.day
        + (153 * m + 2) // 5
        + 365 * y
        + y // 4
        - y // 100
        + y // 400
        - 32045
    )


def sexagenary_day(value: date) -> str:
    """Return the sexagenary day name for a resolved Gregorian civil date.

    Uses the CWA almanac rule: (JDN - 10) modulo 60, with remainder zero
    interpreted as the 60th position (癸亥).
    """
    remainder = (gregorian_jdn(value) - 10) % 60
    sequence_number = remainder if remainder else 60
    index = sequence_number - 1
    return HEAVENLY_STEMS[index % 10] + EARTHLY_BRANCHES[index % 12]
