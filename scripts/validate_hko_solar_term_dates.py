#!/usr/bin/env python3
"""Validate generated solar-term local dates against HKO date-only calendar data.

The 1969 HKO calendar publishes dates, not event times. This validator checks
calendar-date agreement only; it does not claim minute/second accuracy.
"""
import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.solar_terms import TERM_DEFINITIONS, load_solar_term_events

EXPECTED_NAMES = {definition[1] for definition in TERM_DEFINITIONS}
HKT = timezone(timedelta(hours=8))


def load_references(path):
    grouped = defaultdict(dict)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"year", "term_name", "local_date", "timezone", "source_url"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Reference CSV must contain columns: {sorted(required)}")
        for row in reader:
            year = int(row["year"])
            name = row["term_name"].strip()
            if name not in EXPECTED_NAMES:
                raise ValueError(f"Unknown solar-term name: {name}")
            if name in grouped[year]:
                raise ValueError(f"Duplicate reference: {year} {name}")
            local_date = datetime.fromisoformat(row["local_date"]).date()
            if row["timezone"].strip() != "UTC+08:00":
                raise ValueError("HKO solar-term calendar references must use fixed UTC+08:00 standard time")
            if not row["source_url"].startswith("https://www.weather.gov.hk/"):
                raise ValueError(f"Unexpected HKO source URL: {row['source_url']}")
            grouped[year][name] = (local_date, row["source_url"])
    if not grouped:
        raise ValueError("Reference CSV is empty")
    for year, refs in grouped.items():
        if set(refs) != EXPECTED_NAMES or len(refs) != 24:
            missing = sorted(EXPECTED_NAMES - set(refs))
            raise ValueError(f"HKO {year} must contain 24 unique terms; missing={missing}")
    return grouped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", help="Generated solar_terms.json")
    parser.add_argument("--references", type=Path, default=PROJECT_ROOT / "tests/fixtures/hko_solar_term_dates_1969.csv")
    args = parser.parse_args()
    references = load_references(args.references)
    events = load_solar_term_events(args.dataset)
    differences = []
    for year, refs in sorted(references.items()):
        by_name = defaultdict(list)
        for event in events:
            if event.instant_utc.year in (year - 1, year, year + 1):
                by_name[event.term_name].append(event)
        for name, (expected_date, source) in refs.items():
            matches = [event for event in by_name[name] if event.instant_utc.astimezone(HKT).year == year]
            if len(matches) != 1:
                raise SystemExit(f"{year} {name}: expected one generated event, found {len(matches)}")
            actual_date = matches[0].instant_utc.astimezone(HKT).date()
            print(f"{year} {name}: computed_hkt_standard_date={actual_date.isoformat()} HKO_date={expected_date.isoformat()} source={source}")
            if actual_date != expected_date:
                raise SystemExit(f"{year} {name}: date mismatch")
            differences.append(name)
    print(f"PASS: all {len(differences)} HKO date-only references match. No time-of-day precision is asserted.")


if __name__ == "__main__":
    main()
