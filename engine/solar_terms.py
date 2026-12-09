"""Solar-term calculation using apparent geocentric solar ecliptic longitude.

Skyfield is imported only when the DE442s provider is constructed. No network
download is performed by this module; the caller supplies a local BSP file.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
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
    ephemeris_id: str = "DE442s"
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
    if f_left == 0.0:
        return left_utc
    if f_right == 0.0:
        return right_utc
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


def generate_solar_terms_for_year(year, longitude_at, ephemeris_id="DE442s"):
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


class SkyfieldDE442sProvider:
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



def load_solar_term_events(json_path):
    """Load generated JSON events and reject malformed or inconsistent datasets."""
    path = Path(json_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("dataset_version") != "solar-terms-de442s-v1":
        raise ValueError("Unsupported solar-term dataset version")
    if payload.get("ephemeris") != "JPL DE442s":
        raise ValueError("Unexpected ephemeris identifier")
    if payload.get("calculation_library") != "Skyfield":
        raise ValueError("Unexpected astronomy library")
    if payload.get("calculation_library_version") != "1.55":
        raise ValueError("Unexpected Skyfield version; regenerate with pinned Skyfield 1.55")
    if payload.get("time_scale_policy") != "Skyfield built-in Delta-T and leap-second tables":
        raise ValueError("Unexpected time-scale policy")
    ephemeris_hash = payload.get("ephemeris_sha256", "")
    if not isinstance(ephemeris_hash, str) or len(ephemeris_hash) != 64 or any(c not in "0123456789abcdef" for c in ephemeris_hash.lower()):
        raise ValueError("Missing or invalid ephemeris SHA-256")
    if payload.get("coordinate_convention") != "apparent_geocentric_true_ecliptic_equinox_of_date":
        raise ValueError("Unexpected solar coordinate convention")
    raw_events = payload.get("events")
    if not isinstance(raw_events, list) or len(raw_events) != payload.get("event_count"):
        raise ValueError("Solar-term event count does not match dataset metadata")
    events = []
    for raw in raw_events:
        instant = datetime.fromisoformat(raw["instant_utc"])
        if instant.tzinfo is None:
            raise ValueError("Solar-term event timestamp must include a UTC offset")
        expected = next((item for item in TERM_DEFINITIONS if item[1] == raw.get("term_name")), None)
        if expected is None:
            raise ValueError("Unknown solar-term name")
        if float(raw["longitude_degrees"]) != expected[0] or raw["category"] != expected[2] or raw.get("month_branch") != expected[3]:
            raise ValueError(f"Solar-term definition mismatch for {raw['term_name']}")
        if raw.get("ephemeris_id") != "DE442s" or raw.get("coordinate_convention") != payload["coordinate_convention"]:
            raise ValueError("Event provenance does not match dataset metadata")
        events.append(SolarTermEvent(
            term_name=raw["term_name"],
            longitude_degrees=float(raw["longitude_degrees"]),
            category=raw["category"],
            month_branch=raw.get("month_branch"),
            instant_utc=instant.astimezone(UTC),
            ephemeris_id=raw.get("ephemeris_id", "DE442s"),
            coordinate_convention=raw.get("coordinate_convention", ""),
        ))
    if events != sorted(events, key=lambda event: event.instant_utc):
        raise ValueError("Solar-term events are not in chronological order")
    if len({(event.term_name, event.instant_utc) for event in events}) != len(events):
        raise ValueError("Duplicate solar-term events found")
    first_year = payload.get("first_year")
    last_year = payload.get("last_year")
    if not isinstance(first_year, int) or not isinstance(last_year, int) or first_year > last_year:
        raise ValueError("Invalid dataset year range")
    for year in range(first_year, last_year + 1):
        year_events = [event for event in events if event.instant_utc.year == year]
        if len(year_events) != 24 or len({event.term_name for event in year_events}) != 24:
            raise ValueError(f"Year {year} does not contain exactly 24 unique solar terms")
        if sum(event.category == "jie" for event in year_events) != 12:
            raise ValueError(f"Year {year} does not contain exactly 12 Jie terms")
    return events
