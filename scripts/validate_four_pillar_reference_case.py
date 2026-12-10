#!/usr/bin/env python3
"""Validate one documented four-pillar integration case against CWA almanac data."""
import argparse
import sys
from datetime import date, time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.bazi_chart import calculate_four_pillars
from engine.solar_terms import load_solar_term_events


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", help="Generated solar_terms.json containing 2022 events")
    args = parser.parse_args()
    events = load_solar_term_events(args.dataset)
    result = calculate_four_pillars(
        date(2022, 10, 10),
        time(12, 0),
        "Asia/Taipei",
        events,
        day_boundary_rule="zi_zheng",
    )
    expected = {
        "year_pillar": "壬寅",
        "month_pillar": "庚戌",
        "day_pillar": "丙申",
        "hour_pillar": "甲午",
    }
    observed = {key: result[key] for key in expected}
    print(f"2022-10-10 12:00 Asia/Taipei: {observed}")
    print(f"Calculation trace: {result}")
    if observed != expected:
        raise SystemExit(f"Expected {expected}, got {observed}")
    print("PASS: all four pillars match the documented reference case.")


if __name__ == "__main__":
    main()
