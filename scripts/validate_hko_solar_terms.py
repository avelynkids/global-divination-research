#!/usr/bin/env python3
"""Validate 2025-2026 solar terms and 2024 prehistory against HKO minute references.

HKO publishes the times in Hong Kong Time (UTC+8), to the nearest minute.
The 60-second threshold is a source-resolution tolerance, not a claim of
second-level astronomical accuracy.
"""
import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.solar_terms import TERM_DEFINITIONS, load_solar_term_events

UTC = timezone.utc
HKT = timezone(timedelta(hours=8))
TOLERANCE_SECONDS = 60

# Source: HKO 2024-2026 Almanacs and monthly calendar pages.
# Each tuple is (month, day, hour, minute) in HKT.
# 2024 references are the two prehistory boundaries needed for early 2025
# births: preceding Lichun (year pillar) and preceding Daxue (month pillar).
HKO_PREHISTORY_REFERENCES_HKT = {
    2024: {
        "立春": (2, 4, 16, 27),
        "大雪": (12, 6, 23, 17),
    },
}

HKO_REFERENCES_HKT = {
    2025: {
        "小寒": (1, 5, 10, 33),
        "大寒": (1, 20, 4, 0),
        "立春": (2, 3, 22, 10),
        "雨水": (2, 18, 18, 7),
        "驚蟄": (3, 5, 16, 7),
        "春分": (3, 20, 17, 1),
        "清明": (4, 4, 20, 49),
        "穀雨": (4, 20, 3, 56),
        "立夏": (5, 5, 13, 57),
        "小滿": (5, 21, 2, 55),
        "芒種": (6, 5, 17, 57),
        "夏至": (6, 21, 10, 42),
        "小暑": (7, 7, 4, 5),
        "大暑": (7, 22, 21, 29),
        "立秋": (8, 7, 13, 52),
        "處暑": (8, 23, 4, 34),
        "白露": (9, 7, 16, 52),
        "秋分": (9, 23, 2, 19),
        "寒露": (10, 8, 8, 41),
        "霜降": (10, 23, 11, 51),
        "立冬": (11, 7, 12, 4),
        "小雪": (11, 22, 9, 36),
        "大雪": (12, 7, 5, 5),
        "冬至": (12, 21, 23, 3),
    },
    2026: {
        "小寒": (1, 5, 16, 23),
        "大寒": (1, 20, 9, 45),
        "立春": (2, 4, 4, 2),
        "雨水": (2, 18, 23, 52),
        "驚蟄": (3, 5, 21, 59),
        "春分": (3, 20, 22, 46),
        "清明": (4, 5, 2, 40),
        "穀雨": (4, 20, 9, 39),
        "立夏": (5, 5, 19, 49),
        "小滿": (5, 21, 8, 37),
        "芒種": (6, 5, 23, 48),
        "夏至": (6, 21, 16, 25),
        "小暑": (7, 7, 9, 57),
        "大暑": (7, 23, 3, 13),
        "立秋": (8, 7, 19, 43),
        "處暑": (8, 23, 10, 19),
        "白露": (9, 7, 22, 41),
        "秋分": (9, 23, 8, 5),
        "寒露": (10, 8, 14, 29),
        "霜降": (10, 23, 17, 38),
        "立冬": (11, 7, 17, 52),
        "小雪": (11, 22, 15, 23),
        "大雪": (12, 7, 10, 53),
        "冬至": (12, 22, 4, 50),
    },
}


def compare_reference(year, term_name, reference, actual_by_name, differences, failures):
    month, day, hour, minute = reference
    event = actual_by_name.get(term_name)
    if event is None:
        failures.append(f"{year} {term_name}: event not found or not unique")
        return
    reference_utc = datetime(year, month, day, hour, minute, tzinfo=HKT).astimezone(UTC)
    seconds = abs((event.instant_utc - reference_utc).total_seconds())
    differences.append(seconds)
    print(
        f"{year} {term_name}: computed_utc={event.instant_utc.isoformat()} "
        f"HKO_reference_utc={reference_utc.isoformat()} "
        f"absolute_difference_seconds={seconds:.3f}"
    )
    if seconds > TOLERANCE_SECONDS:
        failures.append(
            f"{year} {term_name}: difference {seconds:.3f}s exceeds "
            f"{TOLERANCE_SECONDS}s source-resolution tolerance"
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", help="Generated solar_terms.json")
    args = parser.parse_args()

    expected_names = {definition[1] for definition in TERM_DEFINITIONS}
    failures = []
    for year, references in HKO_REFERENCES_HKT.items():
        if set(references) != expected_names or len(references) != 24:
            failures.append(f"Internal HKO {year} reference table is not exactly 24 unique terms")
    if set(HKO_PREHISTORY_REFERENCES_HKT) != {2024}:
        failures.append("Expected exactly the 2024 prehistory reference set")
    if set(HKO_PREHISTORY_REFERENCES_HKT[2024]) != {"立春", "大雪"}:
        failures.append("2024 prehistory must include exactly 立春 and 大雪")
    if failures:
        raise SystemExit("\n".join(failures))

    events = load_solar_term_events(args.dataset)
    differences = []

    for year, references in HKO_PREHISTORY_REFERENCES_HKT.items():
        year_events = [event for event in events if event.instant_utc.year == year]
        if len(year_events) != 24 or len({event.term_name for event in year_events}) != 24:
            failures.append(
                f"Prehistory year {year} must contain exactly 24 unique events; found {len(year_events)}"
            )
        actual_by_name = {
            name: matches[0]
            for name in {event.term_name for event in year_events}
            if len(matches := [event for event in year_events if event.term_name == name]) == 1
        }
        for term_name, reference in references.items():
            compare_reference(year, term_name, reference, actual_by_name, differences, failures)

    for year, references in HKO_REFERENCES_HKT.items():
        year_events = [event for event in events if event.instant_utc.year == year]
        if len(year_events) != 24:
            failures.append(f"Expected exactly 24 events in {year}; found {len(year_events)}")
        actual_by_name = {}
        for event in year_events:
            actual_by_name.setdefault(event.term_name, []).append(event)
        unique_events = {
            name: matches[0]
            for name, matches in actual_by_name.items()
            if len(matches) == 1
        }
        for term_name, reference in references.items():
            compare_reference(year, term_name, reference, unique_events, differences, failures)

    if failures:
        raise SystemExit("\n".join(failures))

    print(
        f"PASS: all 48 HKO 2025-2026 annual references and 2 HKO 2024 prehistory "
        f"boundaries are within {TOLERANCE_SECONDS}s; "
        f"maximum difference={max(differences):.3f}s."
    )


if __name__ == "__main__":
    main()
