"""Hour-pillar calculation using the traditional Wu Shu Dun rule."""
from datetime import time

STEMS = ("甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸")
BRANCHES = ("子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥")
ZI_START_STEM_BY_DAY_STEM = {
    "甲": "甲", "己": "甲",
    "乙": "丙", "庚": "丙",
    "丙": "戊", "辛": "戊",
    "丁": "庚", "壬": "庚",
    "戊": "壬", "癸": "壬",
}


def branch_for_local_time(value: time) -> str:
    """Return the earthly branch for a normalized local civil time."""
    if not isinstance(value, time):
        raise TypeError("value must be datetime.time")
    hour = value.hour
    if hour in (23, 0):
        return "子"
    return BRANCHES[(hour - 1) // 2 + 1]


def hour_pillar(day_stem: str, branch: str) -> str:
    """Return hour pillar from the effective day stem and hour branch.

    The caller must resolve the local civil date under the selected day-boundary
    rule before supplying day_stem. This function applies Wu Shu Dun only.
    """
    if day_stem not in STEMS:
        raise ValueError(f"Invalid day stem: {day_stem!r}")
    if branch not in BRANCHES:
        raise ValueError(f"Invalid earthly branch: {branch!r}")
    zi_stem = ZI_START_STEM_BY_DAY_STEM[day_stem]
    stem_index = (STEMS.index(zi_stem) + BRANCHES.index(branch)) % 10
    return STEMS[stem_index] + branch


def hour_pillar_for_time(day_stem: str, value: time) -> str:
    """Convenience wrapper for local civil time and effective day stem."""
    return hour_pillar(day_stem, branch_for_local_time(value))
