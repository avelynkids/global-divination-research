#!/usr/bin/env python3
"""Verify all twelve 2022 jie boundaries with generated astronomical instants."""
import argparse
import sys
from datetime import timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.calendar_pillars import year_month_pillars_at
from engine.solar_terms import load_solar_term_events

# (term name, expected year/month immediately before, expected year/month at the instant)
EXPECTED = [
    ("小寒", ("辛丑", "庚子"), ("辛丑", "辛丑")),
    ("立春", ("辛丑", "辛丑"), ("壬寅", "壬寅")),
    ("驚蟄", ("壬寅", "壬寅"), ("壬寅", "癸卯")),
    ("清明", ("壬寅", "癸卯"), ("壬寅", "甲辰")),
    ("立夏", ("壬寅", "甲辰"), ("壬寅", "乙巳")),
    ("芒種", ("壬寅", "乙巳"), ("壬寅", "丙午")),
    ("小暑", ("壬寅", "丙午"), ("壬寅", "丁未")),
    ("立秋", ("壬寅", "丁未"), ("壬寅", "戊申")),
    ("白露", ("壬寅", "戊申"), ("壬寅", "己酉")),
    ("寒露", ("壬寅", "己酉"), ("壬寅", "庚戌")),
    ("立冬", ("壬寅", "庚戌"), ("壬寅", "辛亥")),
    ("大雪", ("壬寅", "辛亥"), ("壬寅", "壬子")),
]


def pillars(result):
    return result.year_pillar, result.month_pillar


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", help="Generated solar_terms.json containing 2022 events")
    args = parser.parse_args()
    events = load_solar_term_events(args.dataset)
    for term_name, expected_before, expected_at in EXPECTED:
        matches = [event for event in events if event.term_name == term_name and event.instant_utc.year == 2022]
        if len(matches) != 1:
            raise SystemExit(f"2022 {term_name}: expected one event, found {len(matches)}")
        instant = matches[0].instant_utc
        before = pillars(year_month_pillars_at(instant - timedelta(microseconds=1), events))
        at = pillars(year_month_pillars_at(instant, events))
        print(f"2022 {term_name}: before={before[0]} {before[1]} at={at[0]} {at[1]}")
        if before != expected_before or at != expected_at:
            raise SystemExit(
                f"2022 {term_name}: expected before={expected_before}, at={expected_at}; "
                f"got before={before}, at={at}"
            )
    print("PASS: all 12 2022 jie boundaries switch year/month pillars at the event instant.")


if __name__ == "__main__":
    main()
