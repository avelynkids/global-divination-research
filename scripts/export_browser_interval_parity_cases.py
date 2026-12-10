#!/usr/bin/env python3
"""Export Python reference results for uncertain local-time year/month intervals."""
import json
import sys
from datetime import date, time
from zoneinfo import ZoneInfo
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.bazi_uncertainty import year_month_pillars_for_precision
from engine.calendar_pillars import JIE_TO_MONTH_BRANCH
from engine.hour_pillar import BRANCHES, branch_for_local_time
from engine.solar_terms import load_solar_term_events


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: export_browser_interval_parity_cases.py SOLAR_TERMS_JSON")
    events = load_solar_term_events(sys.argv[1])
    inputs = []

    for event in events:
        if event.instant_utc.year != 2022 or event.term_name not in JIE_TO_MONTH_BRANCH:
            continue
        local = event.instant_utc.astimezone(ZoneInfo("Asia/Taipei")).replace(tzinfo=None)
        local_time = local.time().replace(microsecond=0)  # Browser input precision is one second.
        branch = branch_for_local_time(local_time)
        opposite_branch = BRANCHES[(BRANCHES.index(branch) + 6) % 12]
        inputs.extend([
            (f"2022 {event.term_name} unknown day", local.date(), "unknown", None, None, None, "Asia/Taipei"),
            (f"2022 {event.term_name} branch containing boundary", local.date(), "branch", None, None, branch, "Asia/Taipei"),
            (f"2022 {event.term_name} approximate containing boundary", local.date(), "approximate", local_time, 15, None, "Asia/Taipei"),
            (f"2022 {event.term_name} opposite branch", local.date(), "branch", None, None, opposite_branch, "Asia/Taipei"),
        ])

    inputs.extend([
        ("ordinary date unknown time", date(2022, 10, 10), "unknown", None, None, None, "Asia/Taipei"),
        ("New York DST fold date unknown", date(2024, 11, 3), "unknown", None, None, None, "America/New_York"),
        ("New York DST fold approximate", date(2024, 11, 3), "approximate", time(1, 30), 30, None, "America/New_York"),
        ("New York DST gap range reaches first valid instant", date(2024, 3, 10), "approximate", time(2, 30), 30, None, "America/New_York"),
        ("New York DST gap range has no valid instant", date(2024, 3, 10), "approximate", time(2, 15), 10, None, "America/New_York"),
        ("Apia skipped civil date", date(2011, 12, 30), "unknown", None, None, None, "Pacific/Apia"),
    ])

    cases = []
    for label, birth_date, precision, local_time, uncertainty, branch, zone in inputs:
        expected = year_month_pillars_for_precision(
            birth_date,
            precision,
            events,
            zone,
            local_time=local_time,
            uncertainty_minutes=uncertainty,
            branch=branch,
        )
        cases.append({
            "label": label,
            "date": birth_date.isoformat(),
            "precision": precision,
            "time": local_time.isoformat() if local_time else "",
            "uncertainty_minutes": uncertainty,
            "branch": branch or "",
            "iana_timezone": zone,
            "expected": expected,
        })

    print(json.dumps({
        "tzdb_version": cases[0]["expected"]["timezone_database_version"],
        "case_count": len(cases),
        "cases": cases,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
