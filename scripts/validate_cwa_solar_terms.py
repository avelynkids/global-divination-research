#!/usr/bin/env python3
"""Validate generated DE442s events against CWA annual calendar PDF references.

CWA values are transcribed as published in Taiwan time (UTC+8), to the
nearest minute. The 60-second tolerance is source-resolution tolerance only.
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

UTC = timezone.utc
TOLERANCE_SECONDS = 60
EXPECTED_NAMES = {definition[1] for definition in TERM_DEFINITIONS}
DEFAULT_REFERENCES = PROJECT_ROOT / "tests" / "fixtures" / "cwa_solar_terms_2024_2026.csv"


def load_references(path):
    grouped = defaultdict(dict)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"year", "term_name", "taiwan_datetime", "source_url", "pdf_page"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Reference CSV must contain columns: {sorted(required)}")
        for row in reader:
            year = int(row["year"])
            name = row["term_name"].strip()
            if name not in EXPECTED_NAMES:
                raise ValueError(f"Unknown solar-term name: {name}")
            if name in grouped[year]:
                raise ValueError(f"Duplicate official reference: {year} {name}")
            local = datetime.fromisoformat(row["taiwan_datetime"])
            if local.tzinfo is None or local.utcoffset() != timedelta(hours=8):
                raise ValueError(f"Official reference must have explicit UTC+8 offset: {row}")
            if not (row["source_url"].startswith("https://www.cwa.gov.tw/") or row["source_url"].startswith("https://data.taipei/")):
                raise ValueError(f"Unexpected official calendar source URL: {row['source_url']}")
            if not row["pdf_page"].isdigit() or int(row["pdf_page"]) < 1:
                raise ValueError(f"Invalid PDF page number: {row['pdf_page']}")
            grouped[year][name] = (local.astimezone(UTC), row["source_url"], row["pdf_page"])
    if not grouped:
        raise ValueError("Official reference CSV is empty")
    for year, references in grouped.items():
        if set(references) != EXPECTED_NAMES or len(references) != 24:
            missing = sorted(EXPECTED_NAMES - set(references))
            extra = sorted(set(references) - EXPECTED_NAMES)
            raise ValueError(f"Year {year} must contain exactly 24 unique terms; missing={missing}, extra={extra}")
    return grouped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", help="Generated solar_terms.json")
    parser.add_argument("--references", type=Path, default=DEFAULT_REFERENCES)
    args = parser.parse_args()

    references = load_references(args.references)
    events = load_solar_term_events(args.dataset)
    failures = []
    differences = []

    for year, year_references in sorted(references.items()):
        year_events = [event for event in events if event.instant_utc.year == year]
        if len(year_events) != 24:
            failures.append(f"Expected 24 generated events for {year}; found {len(year_events)}")
            continue
        by_name = defaultdict(list)
        for event in year_events:
            by_name[event.term_name].append(event)
        for name, (reference_utc, source_url, page) in year_references.items():
            matches = by_name.get(name, [])
            if len(matches) != 1:
                failures.append(f"{year} {name}: expected one generated event; found {len(matches)}")
                continue
            seconds = abs((matches[0].instant_utc - reference_utc).total_seconds())
            differences.append(seconds)
            print(
                f"{year} {name}: computed_utc={matches[0].instant_utc.isoformat()} "
                f"official_reference_utc={reference_utc.isoformat()} "
                f"absolute_difference_seconds={seconds:.3f} "
                f"source={source_url}#page={page}"
            )
            if seconds > TOLERANCE_SECONDS:
                failures.append(
                    f"{year} {name}: difference {seconds:.3f}s exceeds "
                    f"{TOLERANCE_SECONDS}s official minute-resolution tolerance"
                )

    if failures:
        raise SystemExit("\n".join(failures))

    print(
        f"PASS: all {len(differences)} official annual references "
        f"({', '.join(str(year) for year in sorted(references))}) are within "
        f"{TOLERANCE_SECONDS}s; maximum difference={max(differences):.3f}s."
    )


if __name__ == "__main__":
    main()
