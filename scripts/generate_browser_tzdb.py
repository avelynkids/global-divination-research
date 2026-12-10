#!/usr/bin/env python3
"""Generate a compact, version-pinned browser IANA timezone transition table.

The TZif reader is used only at build time. Runtime browser calculations use
the serialized transitions and never consult the browser/OS timezone database.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import TZPATH, ZoneInfo, available_timezones
from zoneinfo import _common, _tzpath

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.birth_time import timezone_database_version

UTC = timezone.utc
RANGE_START = datetime(1969, 12, 29, tzinfo=UTC)
RANGE_END = datetime(2027, 1, 3, tzinfo=UTC)


def read_tzif(zone_key):
    path = _tzpath.find_tzfile(zone_key)
    if path is not None:
        with open(path, "rb") as handle:
            return _common.load_data(handle)
    with _common.load_tzdata(zone_key) as handle:
        return _common.load_data(handle)


def offset_at(zone, timestamp):
    offset = datetime.fromtimestamp(timestamp, UTC).astimezone(zone).utcoffset()
    if offset is None:
        raise RuntimeError("Timezone returned no UTC offset")
    return int(offset.total_seconds())


def first_offset_change(zone, left_timestamp, right_timestamp, old_offset):
    low = left_timestamp + 1
    high = right_timestamp
    while low < high:
        middle = (low + high) // 2
        if offset_at(zone, middle) == old_offset:
            low = middle + 1
        else:
            high = middle
    return low


def append_posix_tail_transitions(zone, scan_start, end_timestamp, transitions, current_offset):
    # Some legacy TZif aliases stop listing explicit transitions and rely on
    # the POSIX footer. Scan only those DST-rule tails, at six-hour intervals.
    cursor = scan_start
    step = 6 * 60 * 60
    while cursor < end_timestamp:
        sample = min(cursor + step, end_timestamp)
        sample_offset = offset_at(zone, sample)
        while sample_offset != current_offset:
            transition_time = first_offset_change(zone, cursor, sample, current_offset)
            new_offset = offset_at(zone, transition_time)
            if transition_time > (transitions[-1][0] if transitions else scan_start - 1):
                transitions.append([transition_time, new_offset])
            current_offset = new_offset
            cursor = transition_time
            sample_offset = offset_at(zone, sample)
        cursor = sample
    return current_offset


def build_zone(zone_key, start_timestamp, end_timestamp):
    zone = ZoneInfo(zone_key)
    trans_idx, trans_times, offsets, _isdst, _abbr, tz_string = read_tzif(zone_key)
    initial_offset = offset_at(zone, start_timestamp)
    transitions = []
    current_offset = initial_offset
    for timestamp, type_index in zip(trans_times, trans_idx):
        timestamp = int(timestamp)
        if not start_timestamp < timestamp <= end_timestamp:
            continue
        new_offset = int(offsets[type_index])
        if new_offset == current_offset:
            continue
        actual_offset = offset_at(zone, timestamp)
        if actual_offset != new_offset:
            raise RuntimeError(
                f"{zone_key}: TZif offset mismatch at {timestamp}: "
                f"table={new_offset}, ZoneInfo={actual_offset}"
            )
        transitions.append([timestamp, new_offset])
        current_offset = new_offset
    last_explicit = max((int(value) for value in trans_times), default=start_timestamp)
    if tz_string and b"," in tz_string and last_explicit < end_timestamp:
        scan_start = max(start_timestamp, last_explicit)
        current_offset = offset_at(zone, scan_start)
        current_offset = append_posix_tail_transitions(
            zone, scan_start, end_timestamp, transitions, current_offset
        )
    end_offset = offset_at(zone, end_timestamp)
    if current_offset != end_offset:
        raise RuntimeError(
            f"{zone_key}: TZif/POSIX transitions do not cover the requested range "
            f"(last table offset {current_offset}, ZoneInfo at end {end_offset})"
        )
    return {
        "initial_offset_seconds": initial_offset,
        "transitions": transitions,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--expected-version", default="2026f")
    args = parser.parse_args()

    version = timezone_database_version()
    if version != args.expected_version:
        raise SystemExit(
            f"Expected IANA tzdb {args.expected_version}, found {version}; "
            "refusing to generate a differently versioned browser table."
        )
    start_timestamp = int(RANGE_START.timestamp())
    end_timestamp = int(RANGE_END.timestamp())
    zone_keys = sorted(available_timezones())
    zones = {}
    total_transitions = 0
    for index, zone_key in enumerate(zone_keys, start=1):
        record = build_zone(zone_key, start_timestamp, end_timestamp)
        zones[zone_key] = record
        total_transitions += len(record["transitions"])
        if index % 100 == 0:
            print(f"Processed {index}/{len(zone_keys)} IANA zones", file=sys.stderr)

    payload = {
        "schema_version": "iana-tzdb-transition-table-v1",
        "tzdb_version": version,
        "supported_birth_years": {"first": 1970, "last": 2026},
        "utc_coverage": {
            "start": RANGE_START.isoformat(),
            "end_exclusive": RANGE_END.isoformat(),
        },
        "zone_count": len(zones),
        "transition_count": total_transitions,
        "zones": zones,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(
        f"Wrote {len(zones)} IANA zones and {total_transitions} transitions "
        f"for tzdb {version} to {output}"
    )


if __name__ == "__main__":
    main()
