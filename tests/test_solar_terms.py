import unittest
from datetime import datetime, timedelta, timezone
from engine.solar_terms import generate_solar_terms_for_year, signed_angle_difference, bisect_longitude_crossing, load_solar_term_events
UTC = timezone.utc

class SyntheticSolarTermTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 1, 1, tzinfo=UTC)
        self.start_longitude = 280.0
        self.daily_rate = 360.0 / 365.2422
    def longitude_at(self, instant):
        days = (instant - self.start).total_seconds() / 86400.0
        return (self.start_longitude + days * self.daily_rate) % 360.0
    def test_angle_difference_handles_zero_wrap(self):
        self.assertAlmostEqual(signed_angle_difference(359.0, 0.0), -1.0)
        self.assertAlmostEqual(signed_angle_difference(1.0, 0.0), 1.0)
    def test_bisection_refines_known_linear_crossing(self):
        result = bisect_longitude_crossing(self.longitude_at, 300.0, self.start, self.start + timedelta(days=30))
        self.assertLess(abs(signed_angle_difference(self.longitude_at(result), 300.0)), 1e-6)
    def test_year_generator_returns_24_sorted_events(self):
        events = generate_solar_terms_for_year(2026, self.longitude_at, "SYNTHETIC")
        self.assertEqual(len(events), 24)
        self.assertEqual(len({e.term_name for e in events}), 24)
        self.assertEqual([e.instant_utc for e in events], sorted(e.instant_utc for e in events))
        self.assertEqual(sum(e.category == "jie" for e in events), 12)
    def test_each_event_maps_to_declared_longitude(self):
        events = generate_solar_terms_for_year(2026, self.longitude_at, "SYNTHETIC")
        for event in events:
            self.assertLess(abs(signed_angle_difference(self.longitude_at(event.instant_utc), event.longitude_degrees)), 1e-6)

    def test_generated_json_loader_rejects_bad_metadata(self):
        import json
        import tempfile
        from pathlib import Path
        payload = {"dataset_version":"wrong","ephemeris":"JPL DE442s",
                   "coordinate_convention":"apparent_geocentric_true_ecliptic_equinox_of_date",
                   "event_count":0,"events":[]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "terms.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_solar_term_events(path)


    def test_valid_versioned_dataset_loads(self):
        import json
        import tempfile
        from datetime import timedelta
        from pathlib import Path
        from engine.solar_terms import TERM_DEFINITIONS
        events = []
        start = datetime(2026, 1, 1, tzinfo=UTC)
        for index, (longitude, name, category, branch) in enumerate(TERM_DEFINITIONS):
            events.append({
                "term_name": name,
                "longitude_degrees": longitude,
                "category": category,
                "month_branch": branch,
                "instant_utc": (start + timedelta(days=index * 15)).isoformat(),
                "ephemeris_id": "DE442s",
                "coordinate_convention": "apparent_geocentric_true_ecliptic_equinox_of_date"
            })
        payload = {
            "dataset_version": "solar-terms-de442s-v1",
            "ephemeris": "JPL DE442s",
            "calculation_library": "Skyfield",
            "calculation_library_version": "1.55",
            "ephemeris_sha256": "0" * 64,
            "time_scale_policy": "Skyfield built-in Delta-T and leap-second tables",
            "coordinate_convention": "apparent_geocentric_true_ecliptic_equinox_of_date",
            "first_year": 2026, "last_year": 2026,
            "event_count": 24, "events": events
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "terms.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            loaded = load_solar_term_events(path)
            self.assertEqual(len(loaded), 24)
            self.assertEqual(loaded[0].term_name, "立春")

    def test_year_range_is_enforced(self):
        with self.assertRaises(ValueError):
            generate_solar_terms_for_year(1849, self.longitude_at)

if __name__ == "__main__":
    unittest.main()
