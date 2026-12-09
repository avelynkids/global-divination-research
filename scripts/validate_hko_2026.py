#!/usr/bin/env python3
"""Cross-check selected 2026 solar-term instants against the HKO Almanac.

HKO publishes the times to the nearest minute in UTC+8. A tolerance of
60 seconds is used only because the source precision is one minute; this is
not an assertion of second-level agreement.
"""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

# Support direct execution from the scripts directory in local and CI runs.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.solar_terms import load_solar_term_events

UTC = timezone.utc
HKO_2026_REFERENCES = {
    "立春": datetime(2026, 2, 3, 20, 2, tzinfo=UTC),  # 4 Feb 04:02 HKT
    "雨水": datetime(2026, 2, 18, 15, 52, tzinfo=UTC), # 18 Feb 23:52 HKT
}
TOLERANCE_SECONDS = 60


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", help="Generated solar_terms.json")
    args = parser.parse_args()
    events = load_solar_term_events(args.dataset)
    failures = []
    for term_name, reference in HKO_2026_REFERENCES.items():
        matches = [e for e in events if e.term_name == term_name and e.instant_utc.year == 2026]
        if len(matches) != 1:
            failures.append(f"{term_name}: expected one 2026 event, found {len(matches)}")
            continue
        seconds = abs((matches[0].instant_utc - reference).total_seconds())
        print(f"{term_name}: computed={matches[0].instant_utc.isoformat()} "
              f"HKO_minute_reference={reference.isoformat()} "
              f"absolute_difference={seconds:.3f}s")
        if seconds > TOLERANCE_SECONDS:
            failures.append(f"{term_name}: difference {seconds:.3f}s exceeds {TOLERANCE_SECONDS}s")
    if failures:
        raise SystemExit("\n".join(failures))
    print("HKO 2026 selected-term checks passed within the one-minute source precision.")


if __name__ == "__main__":
    main()
