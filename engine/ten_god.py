"""Deterministic ten-god mapping for the project's current rule specification.

This module maps a day-master stem and a target stem to a ten-god label.
It does not calculate a birth chart or infer any missing birth data.
"""
from __future__ import annotations

STEMS = {
    "甲": ("木", "陽"), "乙": ("木", "陰"),
    "丙": ("火", "陽"), "丁": ("火", "陰"),
    "戊": ("土", "陽"), "己": ("土", "陰"),
    "庚": ("金", "陽"), "辛": ("金", "陰"),
    "壬": ("水", "陽"), "癸": ("水", "陰"),
}

GENERATES = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
CONTROLS = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def ten_god(day_master: str, target: str) -> str:
    """Return the ten-god label for two heavenly stems.

    Raises:
        ValueError: if either argument is not one of the ten heavenly stems.
    """
    if day_master not in STEMS:
        raise ValueError(f"Invalid day_master stem: {day_master!r}")
    if target not in STEMS:
        raise ValueError(f"Invalid target stem: {target!r}")

    dm_element, dm_polarity = STEMS[day_master]
    target_element, target_polarity = STEMS[target]
    same_polarity = dm_polarity == target_polarity

    if dm_element == target_element:
        return "比肩" if same_polarity else "劫財"
    if GENERATES[dm_element] == target_element:
        return "食神" if same_polarity else "傷官"
    if CONTROLS[dm_element] == target_element:
        return "偏財" if same_polarity else "正財"
    if CONTROLS[target_element] == dm_element:
        return "七殺" if same_polarity else "正官"
    if GENERATES[target_element] == dm_element:
        return "偏印" if same_polarity else "正印"

    raise RuntimeError("Unreachable stem relationship; check stem reference data.")
