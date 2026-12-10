#!/usr/bin/env python3
"""Export Python day/hour results for deterministic browser-module parity tests."""
import json
import sys
from pathlib import Path
from datetime import date, time

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.bazi_day_hour import resolve_day_hour_precision
from engine.hour_pillar import BRANCHES, STEMS, branch_for_local_time, hour_pillar
from engine.sexagenary_day import sexagenary_day

dates = [
    date(1801, 1, 1),
    date(1900, 3, 1),
    date(2000, 2, 29),
    date(2022, 10, 9),
    date(2022, 10, 10),
    date(2022, 10, 11),
    date(2099, 12, 31),
    date(2100, 1, 1),
    date(2149, 12, 31),
]
uncertainty_inputs = [
    ("branch_only_zi", "branch", None, None, "子"),
    ("branch_only_chou", "branch", None, None, "丑"),
    ("exact_late_zi", "exact", time(23, 30), None, None),
    ("approximate_midnight", "approximate", time(23, 30), 30, None),
    ("unknown_time", "unknown", None, None, None),
    ("approximate_hour_boundary", "approximate", time(12, 45), 30, None),
    ("approximate_interval_starts_at_boundary", "approximate", time(13, 31), 31, None),
    ("approximate_second_precision_boundary", "approximate", time(12, 59, 59), 1, None),
]
uncertainty_cases = []
for label, precision, local_time, uncertainty_minutes, branch in uncertainty_inputs:
    expected = resolve_day_hour_precision(
        date(2022, 10, 10),
        precision,
        local_time=local_time,
        uncertainty_minutes=uncertainty_minutes,
        branch=branch,
    )
    uncertainty_cases.append({
        "label": label,
        "date": "2022-10-10",
        "precision": precision,
        "time": local_time.isoformat() if local_time else "",
        "uncertainty_minutes": uncertainty_minutes,
        "branch": branch or "",
        "expected": expected,
    })

payload = {
    "days": [{"date": value.isoformat(), "expected": sexagenary_day(value)} for value in dates],
    "hours": [
        {"day_stem": stem, "branch": branch, "expected": hour_pillar(stem, branch)}
        for stem in STEMS for branch in BRANCHES
    ],
    "uncertainty": uncertainty_cases,
    "invalid_dates": ["2022-02-30"],
    "clock_branches": [
        {"time": time(hour, minute).strftime("%H:%M"), "expected": branch_for_local_time(time(hour, minute))}
        for hour in range(24) for minute in (0, 59)
    ] + [
        {"time": clock_time.strftime("%H:%M:%S"), "expected": branch_for_local_time(clock_time)}
        for clock_time in (time(0,59,59), time(1,0,0), time(22,59,59), time(23,0,0))
    ],
}
print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
