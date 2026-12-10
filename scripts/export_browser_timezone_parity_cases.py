#!/usr/bin/env python3
"""Export Python timezone normalization cases for the browser TZif table."""
import json
import sys
from datetime import date, time, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.birth_time import local_birth_datetime_to_utc, timezone_database_version

VALID = [
    ("Taipei standard time", "2022-10-10", "12:00", "Asia/Taipei", None),
    ("New York before spring gap", "2024-03-10", "01:30", "America/New_York", None),
    ("New York after spring gap", "2024-03-10", "03:30", "America/New_York", None),
    ("New York fold earlier", "2024-11-03", "01:30", "America/New_York", 0),
    ("New York fold later", "2024-11-03", "01:30", "America/New_York", 1),
    ("London historical 1970 BST", "1970-01-01", "00:00", "Europe/London", None),
    ("Apia before date-line change", "2011-12-29", "12:00", "Pacific/Apia", None),
    ("Kathmandu before 15-minute change", "1985-12-31", "23:50", "Asia/Kathmandu", None),
    ("Kathmandu after 15-minute change", "1986-01-01", "00:20", "Asia/Kathmandu", None),
]
INVALID = [
    ("New York spring gap", "2024-03-10", "02:30", "America/New_York", None),
    ("New York ambiguous fold without choice", "2024-11-03", "01:30", "America/New_York", None),
    ("Apia skipped civil date", "2011-12-30", "12:00", "Pacific/Apia", None),
    ("Kathmandu 15-minute gap", "1986-01-01", "00:05", "Asia/Kathmandu", None),
]


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: export_browser_timezone_parity_cases.py tzdb.json")
    tzdb = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if tzdb.get("tzdb_version") != timezone_database_version():
        raise SystemExit("Timezone table version differs from Python ZoneInfo version")
    valid = []
    for label, date_text, time_text, zone, fold in VALID:
        year, month, day = map(int, date_text.split("-"))
        hour, minute = map(int, time_text.split(":"))
        instant = local_birth_datetime_to_utc(
            date(year, month, day), time(hour, minute), zone, fold=fold
        )
        offset = int(instant.astimezone(__import__("zoneinfo").ZoneInfo(zone)).utcoffset().total_seconds())
        valid.append({
            "label": label,
            "date": date_text,
            "time": time_text,
            "zone": zone,
            "fold": fold,
            "expected_utc": instant.isoformat(),
            "expected_offset_seconds": offset,
            "expected_fold": fold if fold is not None else 0,
        })
    invalid = [
        {"label": label, "date": date_text, "time": time_text, "zone": zone, "fold": fold}
        for label, date_text, time_text, zone, fold in INVALID
    ]
    print(json.dumps({"tzdb_version": tzdb["tzdb_version"], "valid": valid, "invalid": invalid}, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
