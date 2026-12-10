#!/usr/bin/env python3
"""Export Python day/hour results for deterministic browser-module parity tests."""
import json
import sys
from pathlib import Path
from datetime import date, time

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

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
payload = {
    "days": [{"date": value.isoformat(), "expected": sexagenary_day(value)} for value in dates],
    "hours": [
        {"day_stem": stem, "branch": branch, "expected": hour_pillar(stem, branch)}
        for stem in STEMS for branch in BRANCHES
    ],
    "clock_branches": [
        {"time": time(hour, minute).strftime("%H:%M"), "expected": branch_for_local_time(time(hour, minute))}
        for hour in range(24) for minute in (0, 59)
    ] + [
        {"time": clock_time.strftime("%H:%M:%S"), "expected": branch_for_local_time(clock_time)}
        for clock_time in (time(0,59,59), time(1,0,0), time(22,59,59), time(23,0,0))
    ],
}
print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
