#!/usr/bin/env python3
"""Generate a versioned local JSON solar-term dataset from a local DE442s file."""
import argparse, json, hashlib, skyfield, sys
from pathlib import Path

# When executed as python scripts/generate_solar_terms.py, Python places
# scripts/ (not the repository root) at sys.path[0]. Add the project root so
# the sibling engine package is importable in local and CI environments.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.solar_terms import SUPPORTED_FIRST_YEAR, SUPPORTED_LAST_YEAR, SkyfieldDE442sProvider

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ephemeris", required=True, help="Path to local de442s.bsp")
    parser.add_argument("--start-year", type=int, default=2026)
    parser.add_argument("--end-year", type=int, default=2026)
    parser.add_argument("--output", default="data/solar_terms.json")
    args = parser.parse_args()
    if args.start_year > args.end_year:
        parser.error("--start-year must be <= --end-year")
    if args.start_year < SUPPORTED_FIRST_YEAR or args.end_year > SUPPORTED_LAST_YEAR:
        parser.error(f"Supported range is {SUPPORTED_FIRST_YEAR}-{SUPPORTED_LAST_YEAR}")
    ephemeris_path = Path(args.ephemeris)
    ephemeris_sha256 = hashlib.sha256(ephemeris_path.read_bytes()).hexdigest()
    provider = SkyfieldDE442sProvider(ephemeris_path)
    try:
        events = [event for year in range(args.start_year,args.end_year+1) for event in provider.generate_year(year)]
    finally:
        provider.close()
    payload = {
        "dataset_version":"solar-terms-de442s-v1",
        "ephemeris":"JPL DE442s",
        "calculation_library":"Skyfield",
        "calculation_library_version":".".join(str(x) for x in skyfield.VERSION),
        "ephemeris_sha256":ephemeris_sha256,
        "time_scale_policy":"Skyfield built-in Delta-T and leap-second tables",
        "coordinate_convention":"apparent_geocentric_true_ecliptic_equinox_of_date",
        "first_year":args.start_year,"last_year":args.end_year,"event_count":len(events),
        "events":[{
            "term_name":e.term_name,"longitude_degrees":e.longitude_degrees,
            "category":e.category,"month_branch":e.month_branch,
            "instant_utc":e.instant_utc.isoformat(),"ephemeris_id":e.ephemeris_id,
            "coordinate_convention":e.coordinate_convention
        } for e in sorted(events,key=lambda e:e.instant_utc)]
    }
    output=Path(args.output)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Wrote {len(events)} events to {output}")

if __name__ == "__main__":
    main()
