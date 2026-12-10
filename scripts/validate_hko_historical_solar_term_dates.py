#!/usr/bin/env python3
"""Compare static HKO date-only references with the DE442s candidate dataset.

HKO explains that solar-term calendar dates use Hong Kong Standard Time
(UTC+8), not the historical daylight-saving civil offset. This validator
compares fixed UTC+8 dates only; it makes no minute/second accuracy claim.
"""
from __future__ import annotations

import argparse
import csv
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.solar_terms import load_solar_term_events

HKT = timezone(timedelta(hours=8))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("solar_terms_json")
    parser.add_argument(
        "--references",
        type=Path,
        default=PROJECT_ROOT / "tests/fixtures/hko_solar_term_dates_1970_2011.csv",
    )
    parser.add_argument("--boundary-window-seconds", type=float, default=60.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    events = load_solar_term_events(args.solar_terms_json)
    event_index = {(event.instant_utc.year, event.term_name): event for event in events}
    with args.references.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"year", "term_name", "hko_standard_date", "source_url", "pdf_page", "precision", "timezone"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"HKO fixture missing columns: {sorted(required)}")
        references = list(reader)
    if not references:
        raise ValueError("HKO reference fixture is empty")

    grouped: dict[int, list[dict[str, str]]] = {}
    for row in references:
        year = int(row["year"])
        if row["timezone"] != "UTC+08:00":
            raise ValueError(f"{year} {row['term_name']}: expected fixed UTC+08:00")
        if row["precision"] != "date_only" or row["pdf_page"] != "1":
            raise ValueError(f"{year} {row['term_name']}: unexpected HKO source precision/page")
        if not row["source_url"].startswith("https://www.weather.gov.hk/"):
            raise ValueError(f"Unexpected HKO source URL: {row['source_url']}")
        date.fromisoformat(row["hko_standard_date"])
        grouped.setdefault(year, []).append(row)

    report_rows = []
    mismatches = []
    borderline = []
    exact_matches = 0
    for year, year_rows in sorted(grouped.items()):
        if len(year_rows) != 24 or len({row["term_name"] for row in year_rows}) != 24:
            raise ValueError(f"HKO {year}: expected 24 unique solar-term references, got {len(year_rows)}")
        for row in year_rows:
            name = row["term_name"]
            reference_date = date.fromisoformat(row["hko_standard_date"])
            event = event_index.get((year, name))
            if event is None:
                raise ValueError(f"Candidate dataset missing {year} {name}")
            calculated_hkt = event.instant_utc.astimezone(HKT)
            calculated_date = calculated_hkt.date()
            seconds_since_midnight = (
                calculated_hkt.hour * 3600
                + calculated_hkt.minute * 60
                + calculated_hkt.second
                + calculated_hkt.microsecond / 1_000_000
            )
            distance_to_midnight = min(seconds_since_midnight, 86400 - seconds_since_midnight)
            status = "match"
            if calculated_date != reference_date:
                difference_days = (calculated_date - reference_date).days
                if abs(difference_days) == 1 and distance_to_midnight <= args.boundary_window_seconds:
                    status = "midnight_boundary_ambiguous"
                    borderline.append(
                        f"{year} {name}: HKO={reference_date}, DE442s={calculated_hkt.isoformat()}, "
                        f"{distance_to_midnight:.3f}s from midnight"
                    )
                else:
                    mismatches.append(
                        f"{year} {name}: HKO={reference_date} calculated={calculated_date}"
                    )
            else:
                exact_matches += 1
            report_rows.append({
                **row,
                "calculated_hkt_standard_date": calculated_date.isoformat(),
                "calculated_hkt_datetime": calculated_hkt.isoformat(),
                "distance_to_midnight_seconds": round(distance_to_midnight, 6),
                "validation_status": status,
            })
        print(f"Validated HKO {year}: 24 date-only references", flush=True)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(report_rows[0]))
            writer.writeheader()
            writer.writerows(report_rows)

    if mismatches:
        raise SystemExit(
            f"FAIL: {len(mismatches)} HKO historical date mismatches:{chr(10)}"
            + chr(10).join(mismatches[:100])
        )

    print(
        f"PASS: {exact_matches}/{len(report_rows)} HKO historical solar-term dates exactly match "
        f"fixed UTC+8 standard time; {len(borderline)} one-day difference(s) are within "
        f"{args.boundary_window_seconds:g} seconds of midnight. Date-only validation; "
        "no time-of-day precision is asserted."
    )
    for item in borderline:
        print(f"BOUNDARY REVIEW: {item}")


if __name__ == "__main__":
    main()
