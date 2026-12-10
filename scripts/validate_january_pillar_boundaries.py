#!/usr/bin/env python3
"""Exercise real January birth-date pillar calculations using prior-year event datasets."""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.calendar_pillars import year_month_pillars_at
from engine.solar_terms import load_solar_term_events

UTC = timezone.utc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--events-1969", required=True)
    parser.add_argument("--events-2012", required=True)
    args = parser.parse_args()

    cases = [
        (datetime(1969, 12, 31, 16, 0, tzinfo=timezone.utc), args.events_1969, ("己酉", "丙子"), "1970-01-01 00:00 Asia/Taipei"),
        (datetime(2012, 12, 31, 16, 0, tzinfo=timezone.utc), args.events_2012, ("壬辰", "壬子"), "2013-01-01 00:00 Asia/Taipei"),
    ]
    for instant, dataset, expected, label in cases:
        events = load_solar_term_events(dataset)
        actual = year_month_pillars_at(instant, events)
        observed = (actual.year_pillar, actual.month_pillar)
        print(f"{label}: year={observed[0]} month={observed[1]} preceding_lichun={actual.year_boundary_utc} preceding_jie={actual.month_boundary_term}@{actual.month_boundary_utc}")
        if observed != expected:
            raise SystemExit(f"{label}: expected {expected}, got {observed}")
    print("PASS: January 1970 and January 2013 use the verified previous-year Lichun and Daxue events.")


if __name__ == "__main__":
    main()
