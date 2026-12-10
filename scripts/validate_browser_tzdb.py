#!/usr/bin/env python3
"""Validate the generated, version-pinned browser IANA timezone table."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, available_timezones

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.birth_time import timezone_database_version

UTC = timezone.utc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset")
    parser.add_argument("--expected-version", default="2026f")
    args = parser.parse_args()
    payload = json.loads(Path(args.dataset).read_text(encoding="utf-8"))
    if payload.get("schema_version") != "iana-tzdb-transition-table-v1":
        raise SystemExit("Unexpected browser timezone table schema")
    if payload.get("tzdb_version") != args.expected_version:
        raise SystemExit(f"Expected tzdb {args.expected_version}, got {payload.get('tzdb_version')}")
    if timezone_database_version() != args.expected_version:
        raise SystemExit("Installed Python tzdb does not match generated table version")
    zones = payload.get("zones")
    expected_zones = available_timezones()
    if not isinstance(zones, dict) or set(zones) != expected_zones:
        raise SystemExit("Browser timezone table does not cover exactly the installed IANA zone keys")
    start = int(datetime.fromisoformat(payload["utc_coverage"]["start"]).timestamp())
    end = int(datetime.fromisoformat(payload["utc_coverage"]["end_exclusive"]).timestamp())
    total = 0
    for key, record in zones.items():
        initial = record.get("initial_offset_seconds")
        transitions = record.get("transitions")
        if not isinstance(initial, int) or not isinstance(transitions, list):
            raise SystemExit(f"{key}: malformed zone record")
        previous_time = start
        previous_offset = initial
        for item in transitions:
            if not isinstance(item, list) or len(item) != 2:
                raise SystemExit(f"{key}: malformed transition record")
            timestamp, offset = item
            if not isinstance(timestamp, int) or not isinstance(offset, int):
                raise SystemExit(f"{key}: transition values must be integers")
            if not previous_time < timestamp <= end:
                raise SystemExit(f"{key}: transition timestamps are not strictly increasing/in range")
            if offset == previous_offset:
                raise SystemExit(f"{key}: redundant transition with unchanged offset")
            previous_time, previous_offset = timestamp, offset
        zone = ZoneInfo(key)
        actual_start = int(datetime.fromtimestamp(start, UTC).astimezone(zone).utcoffset().total_seconds())
        actual_end = int(datetime.fromtimestamp(end, UTC).astimezone(zone).utcoffset().total_seconds())
        if actual_start != initial or actual_end != previous_offset:
            raise SystemExit(f"{key}: initial or final offset does not match ZoneInfo")
        total += len(transitions)
    if zones["Asia/Taipei"]["initial_offset_seconds"] != 28800:
        raise SystemExit("Asia/Taipei must begin with UTC+8")
    if zones["Asia/Taipei"]["transitions"]:
        raise SystemExit("Asia/Taipei is expected to have no transitions in this range")
    if not zones["America/New_York"]["transitions"]:
        raise SystemExit("America/New_York must contain DST transitions")
    if payload.get("zone_count") != len(zones) or payload.get("transition_count") != total:
        raise SystemExit("Timezone table metadata counts do not match its contents")
    print(f"PASS: {len(zones)} IANA zones and {total} transitions validated for tzdb {args.expected_version}.")


if __name__ == "__main__":
    main()
