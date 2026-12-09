"""Solar-term calculation using apparent geocentric solar ecliptic longitude.

Skyfield is imported only when the DE440s provider is constructed. No network
download is performed by this module; the caller supplies a local BSP file.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

UTC = timezone.utc
SUPPORTED_FIRST_YEAR = 1850
SUPPORTED_LAST_YEAR = 2149
SCAN_STEP = timedelta(hours=6)

TERM_DEFINITIONS = (
    (315.0, "立春", "jie", "寅"), (330.0, "雨水", "zhongqi", None),
    (345.0, "驚蟄", "jie", "卯"), (0.0, "春分", "zhongqi", None),
    (15.0, "清明", "jie", "辰"), (30.0, "穀雨", "zhongqi", None),
    (45.0, "立夏", "jie", "巳"), (60.0, "小滿", "zhongqi", None),
    (75.0, "芒種", "jie", "午"), (90.0, "夏至", "zhongqi", None),
    (105.0, "小暑", "jie", "未"), (120.0, "大暑", "zhongqi", None),
    (135.0, "立秋", "jie", "申"), (150.0, "處暑", "zhongqi", None),
    (165.0, "白露", "jie", "酉"), (180.0, "秋分", "zhongqi", None),
    (195.0, "寒露", "jie", "戌"), (210.0, "霜降", "zhongqi", None),
    (225.0, "立冬", "jie", "亥"), (240.0, "小雪", "zhongqi", None),
    (255.0, "大雪", "jie", "子"), (270.0, "冬至", "zhongqi", None),
    (285.0, "小寒", "jie", "丑"), (300.0, "大寒", "zhongqi", None),
)


@dataclass(frozen=True)
class SolarTermEvent:
    term_name: str
    longitude_degrees: float
    category: str
    month_branch: str | None
    instant_utc: datetime
    ephemeris_id: str = "DE440s"
    coordinate_convention: str = "apparent_geocentric_true_ecliptic_equinox_of_date"


def signed_angle_difference(angle: float, target: float) -> float:
    return (angle - target + 180.0) % 360.0 - 180.0


def bisect_longitude_crossing(longitude_at, target_degrees, left_utc, right_utc,
                              tolerance_seconds=0.25):
    if left_utc.tzinfo is None or right_utc.tzinfo is None:
        raise ValueError("Crossing bracket datetimes must be timezone-aware")
    left_utc, right_utc = left_utc.astimezone(UTC), right_utc.astimezone(UTC)
    if not left_utc < right_utc:
        raise ValueError("left_utc must be earlier than right_utc")
    f_left = signed_angle_difference(longitude_at(left_utc), target_degrees)
    f_right = signed_angle_difference(longitude_at(right_utc), target_degrees)
    if not (f_left <= 0.0 <= f_right):
        raise ValueError("The supplied interval does not bracket a forward crossing")
    while (right_utc - left_utc).total_seconds() > tolerance_seconds:
        midpoint = left_utc + (right_utc - left_utc) / 2
        f_mid = signed_angle_difference(longitude_at(midpoint), target_degrees)
        if f_mid < 0.0:
            left_utc = midpoint
        else:
            right_utc = midpoint
    return left_utc + (right_utc - left_utc) / 2


def generate_solar_terms_for_year(year, longitude_at, ephemeris_id="DE440s"):
    if not SUPPORTED_FIRST_YEAR <= year <= SUPPORTED_LAST_YEAR:
        raise ValueError(f"Supported solar-term years are {SUPPORTED_FIRST_YEAR}-{SUPPORTED_LAST_YEAR}")
    start = datetime(year, 1, 1, tzinfo=UTC)
    end = datetime(year + 1, 1, 1, tzinfo=UTC)
    t0 = start
    lon0 = longitude_at(t0) % 360.0
    unwrapped0 = lon0
    found = {}
    while t0 < end:
        t1 = min(t0 + SCAN_STEP, end)
        lon1 = longitude_at(t1) % 360.0
        forward_delta = (lon1 - lon0) % 360.0
        if not 0.0 < forward_delta < 2.0:
            raise ValueError("Solar longitude did not advance by a plausible amount")
        unwrapped1 = unwrapped0 + forward_delta
        for target, name, category, month_branch in TERM_DEFINITIONS:
            candidate = target
            while candidate <= unwrapped0:
                candidate += 360.0
            if unwrapped0 < candidate <= unwrapped1:
                crossing = bisect_longitude_crossing(longitude_at, target, t0, t1)
                found[name] = SolarTermEvent(
                    name, target, category, month_branch, crossing, ephemeris_id
                )
        t0, lon0, unwrapped0 = t1, lon1, unwrapped1
    if len(found) != 24:
        missing = sorted(set(x[1] for x in TERM_DEFINITIONS) - set(found))
        raise RuntimeError(f"Expected 24 solar terms for {year}; missing: {missing}")
    return sorted(found.values(), key=lambda event: event.instant_utc)


class SkyfieldDE440sProvider:
    """Local-file Skyfield provider. It never downloads ephemeris files."""
    def __init__(self, ephemeris_path):
        path = Path(ephemeris_path)
        if not path.is_file():
            raise FileNotFoundError(f"Local JPL ephemeris file not found: {path}")
        try:
            from skyfield.api import load, load_file
            from skyfield.framelib import ecliptic_frame
        except ImportError as exc:
            raise RuntimeError("Install the free skyfield Python package first") from exc
        self._ts = load.timescale(builtin=True)
        self._ephemeris = load_file(str(path))
        self._earth = self._ephemeris["earth"]
        self._sun = self._ephemeris["sun"]
        self._ecliptic_frame = ecliptic_frame

    def apparent_geocentric_solar_longitude(self, instant_utc):
        if instant_utc.tzinfo is None:
            raise ValueError("instant_utc must be timezone-aware")
        t = self._ts.from_datetime(instant_utc.astimezone(UTC))
        apparent = self._earth.at(t).observe(self._sun).apparent()
        _, longitude, _ = apparent.frame_latlon(self._ecliptic_frame)
        return longitude.degrees % 360.0

    def generate_year(self, year):
        return generate_solar_terms_for_year(year, self.apparent_geocentric_solar_longitude)

    def close(self):
        self._ephemeris.close()
