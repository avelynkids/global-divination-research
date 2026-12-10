#!/usr/bin/env python3
"""Validate selected 2013-2016 and 2025-2028 years plus 2024 prehistory against HKO minute references.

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
HKO_REFERENCES_HKT = {
    2013: {
        "小寒": (1, 5, 12, 34), "大寒": (1, 20, 5, 52),
        "立春": (2, 4, 0, 13), "雨水": (2, 18, 20, 2),
        "驚蟄": (3, 5, 18, 15), "春分": (3, 20, 19, 2),
        "清明": (4, 4, 23, 2), "穀雨": (4, 20, 6, 3),
        "立夏": (5, 5, 16, 18), "小滿": (5, 21, 5, 9),
        "芒種": (6, 5, 20, 23), "夏至": (6, 21, 13, 4),
        "小暑": (7, 7, 6, 35), "大暑": (7, 22, 23, 56),
        "立秋": (8, 7, 16, 20), "處暑": (8, 23, 7, 2),
        "白露": (9, 7, 19, 16), "秋分": (9, 23, 4, 44),
        "寒露": (10, 8, 10, 58), "霜降": (10, 23, 14, 10),
        "立冬": (11, 7, 14, 14), "小雪": (11, 22, 11, 48),
        "大雪": (12, 7, 7, 9), "冬至": (12, 22, 1, 11),
    },
    2014: {
        "小寒": (1, 5, 18, 24), "大寒": (1, 20, 11, 51),
        "立春": (2, 4, 6, 3), "雨水": (2, 19, 1, 59),
        "驚蟄": (3, 6, 0, 2), "春分": (3, 21, 0, 57),
        "清明": (4, 5, 4, 47), "穀雨": (4, 20, 11, 56),
        "立夏": (5, 5, 21, 59), "小滿": (5, 21, 10, 59),
        "芒種": (6, 6, 2, 3), "夏至": (6, 21, 18, 51),
        "小暑": (7, 7, 12, 15), "大暑": (7, 23, 5, 41),
        "立秋": (8, 7, 22, 2), "處暑": (8, 23, 12, 46),
        "白露": (9, 8, 1, 1), "秋分": (9, 23, 10, 29),
        "寒露": (10, 8, 16, 47), "霜降": (10, 23, 19, 57),
        "立冬": (11, 7, 20, 7), "小雪": (11, 22, 17, 38),
        "大雪": (12, 7, 13, 4), "冬至": (12, 22, 7, 3),
    },
    2015: {
        "小寒": (1, 6, 0, 21), "大寒": (1, 20, 17, 43),
        "立春": (2, 4, 11, 58), "雨水": (2, 19, 7, 50),
        "驚蟄": (3, 6, 5, 56), "春分": (3, 21, 6, 45),
        "清明": (4, 5, 10, 39), "穀雨": (4, 20, 17, 42),
        "立夏": (5, 6, 3, 53), "小滿": (5, 21, 16, 45),
        "芒種": (6, 6, 7, 58), "夏至": (6, 22, 0, 38),
        "小暑": (7, 7, 18, 12), "大暑": (7, 23, 11, 30),
        "立秋": (8, 8, 4, 1), "處暑": (8, 23, 18, 37),
        "白露": (9, 8, 7, 0), "秋分": (9, 23, 16, 21),
        "寒露": (10, 8, 22, 43), "霜降": (10, 24, 1, 47),
        "立冬": (11, 8, 1, 59), "小雪": (11, 22, 23, 25),
        "大雪": (12, 7, 18, 53), "冬至": (12, 22, 12, 48),
    },
    2016: {
        "小寒": (1, 6, 6, 8), "大寒": (1, 20, 23, 27),
        "立春": (2, 4, 17, 46), "雨水": (2, 19, 13, 34),
        "驚蟄": (3, 5, 11, 44), "春分": (3, 20, 12, 30),
        "清明": (4, 4, 16, 28), "穀雨": (4, 19, 23, 29),
        "立夏": (5, 5, 9, 42), "小滿": (5, 20, 22, 36),
        "芒種": (6, 5, 13, 49), "夏至": (6, 21, 6, 34),
        "小暑": (7, 7, 0, 3), "大暑": (7, 22, 17, 30),
        "立秋": (8, 7, 9, 53), "處暑": (8, 23, 0, 38),
        "白露": (9, 7, 12, 51), "秋分": (9, 22, 22, 21),
        "寒露": (10, 8, 4, 33), "霜降": (10, 23, 7, 46),
        "立冬": (11, 7, 7, 48), "小雪": (11, 22, 5, 22),
        "大雪": (12, 7, 0, 41), "冬至": (12, 21, 18, 44),
    },
    2024: {
        "小寒": (1, 6, 4, 49), "大寒": (1, 20, 22, 7),
        "立春": (2, 4, 16, 27), "雨水": (2, 19, 12, 13),
        "驚蟄": (3, 5, 10, 23), "春分": (3, 20, 11, 6),
        "清明": (4, 4, 15, 2), "穀雨": (4, 19, 22, 0),
        "立夏": (5, 5, 8, 10), "小滿": (5, 20, 21, 0),
        "芒種": (6, 5, 12, 10), "夏至": (6, 21, 4, 51),
        "小暑": (7, 6, 22, 20), "大暑": (7, 22, 15, 44),
        "立秋": (8, 7, 8, 9), "處暑": (8, 22, 22, 55),
        "白露": (9, 7, 11, 11), "秋分": (9, 22, 20, 44),
        "寒露": (10, 8, 3, 0), "霜降": (10, 23, 6, 15),
        "立冬": (11, 7, 6, 20), "小雪": (11, 22, 3, 56),
        "大雪": (12, 6, 23, 17), "冬至": (12, 21, 17, 21),
    },
    2024: {
        "小寒": (1, 6, 4, 49), "大寒": (1, 20, 22, 7),
        "立春": (2, 4, 16, 27), "雨水": (2, 19, 12, 13),
        "驚蟄": (3, 5, 10, 23), "春分": (3, 20, 11, 6),
        "清明": (4, 4, 15, 2), "穀雨": (4, 19, 22, 0),
        "立夏": (5, 5, 8, 10), "小滿": (5, 20, 21, 0),
        "芒種": (6, 5, 12, 10), "夏至": (6, 21, 4, 51),
        "小暑": (7, 6, 22, 20), "大暑": (7, 22, 15, 44),
        "立秋": (8, 7, 8, 9), "處暑": (8, 22, 22, 55),
        "白露": (9, 7, 11, 11), "秋分": (9, 22, 20, 44),
        "寒露": (10, 8, 3, 0), "霜降": (10, 23, 6, 15),
        "立冬": (11, 7, 6, 20), "小雪": (11, 22, 3, 56),
        "大雪": (12, 6, 23, 17), "冬至": (12, 21, 17, 21),
    },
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
    2027: {
        "小寒": (1, 5, 22, 10), "大寒": (1, 20, 15, 30),
        "立春": (2, 4, 9, 46), "雨水": (2, 19, 5, 33),
        "驚蟄": (3, 6, 3, 40), "春分": (3, 21, 4, 25),
        "清明": (4, 5, 8, 17), "穀雨": (4, 20, 15, 18),
        "立夏": (5, 6, 1, 25), "小滿": (5, 21, 14, 18),
        "芒種": (6, 6, 5, 26), "夏至": (6, 21, 22, 11),
        "小暑": (7, 7, 15, 37), "大暑": (7, 23, 9, 5),
        "立秋": (8, 8, 1, 27), "處暑": (8, 23, 16, 14),
        "白露": (9, 8, 4, 28), "秋分": (9, 23, 14, 2),
        "寒露": (10, 8, 20, 17), "霜降": (10, 23, 23, 33),
        "立冬": (11, 7, 23, 39), "小雪": (11, 22, 21, 16),
        "大雪": (12, 7, 16, 38), "冬至": (12, 22, 10, 42),
    },
    2028: {
        "小寒": (1, 6, 3, 55), "大寒": (1, 20, 21, 22),
        "立春": (2, 4, 15, 31), "雨水": (2, 19, 11, 26),
        "驚蟄": (3, 5, 9, 25), "春分": (3, 20, 10, 17),
        "清明": (4, 4, 14, 3), "穀雨": (4, 19, 21, 9),
        "立夏": (5, 5, 7, 12), "小滿": (5, 20, 20, 10),
        "芒種": (6, 5, 11, 16), "夏至": (6, 21, 4, 2),
        "小暑": (7, 6, 21, 30), "大暑": (7, 22, 14, 54),
        "立秋": (8, 7, 7, 21), "處暑": (8, 22, 22, 1),
        "白露": (9, 7, 10, 22), "秋分": (9, 22, 19, 45),
        "寒露": (10, 8, 2, 9), "霜降": (10, 23, 5, 13),
        "立冬": (11, 7, 5, 27), "小雪": (11, 22, 2, 54),
        "大雪": (12, 6, 22, 25), "冬至": (12, 21, 16, 20),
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
    if failures:
        raise SystemExit("\n".join(failures))

    events = load_solar_term_events(args.dataset)
    differences = []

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
        f"PASS: all 216 HKO annual references (2013-2016, 2024-2028) and 2 HKO 2024 prehistory "
        f"boundaries are within {TOLERANCE_SECONDS}s; "
        f"maximum difference={max(differences):.3f}s."
    )


if __name__ == "__main__":
    main()
