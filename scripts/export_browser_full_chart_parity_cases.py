#!/usr/bin/env python3
"""Export exact-time four-pillar cases for browser/Python integration parity."""
import json
import sys
from datetime import date, time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.bazi_chart import calculate_four_pillars
from engine.solar_terms import load_solar_term_events

CASES = [
    ("Taipei noon reference", "2022-10-10", "12:00", "Asia/Taipei", None),
    ("Taipei New Year date", "2022-01-01", "00:00", "Asia/Taipei", None),
    ("New York DST fold earlier", "2024-11-03", "01:30", "America/New_York", 0),
    ("New York DST fold later", "2024-11-03", "01:30", "America/New_York", 1),
    ("New York after spring gap", "2024-03-10", "03:30", "America/New_York", None),
    ("Kathmandu non-hour offset", "2022-03-15", "12:00", "Asia/Kathmandu", None),
    ("Taipei 2026 birth", "2026-02-04", "12:00", "Asia/Taipei", None),
    ("Zi hour begins at 23:00:00", "2022-10-10", "23:00:00", "Asia/Taipei", None),
    ("Zi hour last second", "2022-10-10", "23:59:59", "Asia/Taipei", None),
    ("Zi hour after midnight", "2022-10-11", "00:00:00", "Asia/Taipei", None),
    ("Chou hour begins at 01:00:00", "2022-10-11", "01:00:00", "Asia/Taipei", None),
]


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: export_browser_full_chart_parity_cases.py solar_terms.json timezone_table.json")
    solar_path = Path(sys.argv[1])
    timezone_path = Path(sys.argv[2])
    solar_payload = json.loads(solar_path.read_text(encoding="utf-8"))
    timezone_payload = json.loads(timezone_path.read_text(encoding="utf-8"))
    events = load_solar_term_events(solar_path)
    cases = []
    for label, date_text, time_text, zone, fold in CASES:
        year, month, day = map(int, date_text.split("-"))
        clock_parts = list(map(int, time_text.split(":")))
        hour, minute = clock_parts[:2]
        second = clock_parts[2] if len(clock_parts) == 3 else 0
        result = calculate_four_pillars(
            date(year, month, day),
            time(hour, minute, second),
            zone,
            events,
            day_boundary_rule="zi_zheng",
            fold=fold,
        )
        cases.append({
            "label": label,
            "date": date_text,
            "time": time_text,
            "zone": zone,
            "fold": fold,
            "expected": result,
        })
    print(json.dumps({
        "solar_events": solar_payload["events"],
        "timezone_database": timezone_payload,
        "cases": cases,
    }, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
