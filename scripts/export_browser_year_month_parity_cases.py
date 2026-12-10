#!/usr/bin/env python3
"""Export Python year/month pillar cases for browser-module parity validation."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.calendar_pillars import year_month_pillars_at
from engine.solar_terms import load_solar_term_events

UTC = timezone.utc


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: export_browser_year_month_parity_cases.py solar_terms.json")
    path = Path(sys.argv[1])
    payload = json.loads(path.read_text(encoding="utf-8"))
    events = load_solar_term_events(path)
    instants = [
        ("2022-01-01 00:00 Asia/Taipei", datetime(2022, 1, 1, 0, 0, tzinfo=ZoneInfo("Asia/Taipei")).astimezone(UTC)),
        ("2022-10-10 12:00 Asia/Taipei", datetime(2022, 10, 10, 12, 0, tzinfo=ZoneInfo("Asia/Taipei")).astimezone(UTC)),
    ]
    for event in events:
        if event.instant_utc.year == 2022 and event.category == "jie":
            instants.append((f"2022 {event.term_name} -1 second", event.instant_utc - timedelta(seconds=1)))
            instants.append((f"2022 {event.term_name} -1 microsecond", event.instant_utc - timedelta(microseconds=1)))
            instants.append((f"2022 {event.term_name} exact", event.instant_utc))
    cases = []
    for label, instant in instants:
        result = year_month_pillars_at(instant, events)
        cases.append({
            "label": label,
            "instant_utc": instant.isoformat(),
            "expected_year": result.year_pillar,
            "expected_month": result.month_pillar,
            "expected_year_boundary_utc": result.year_boundary_utc,
            "expected_month_boundary_utc": result.month_boundary_utc,
        })
    print(json.dumps({"events": payload["events"], "cases": cases}, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
