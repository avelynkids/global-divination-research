import unittest
from datetime import date, time

from engine.bazi_day_hour import calculate_day_hour_pillars, resolve_day_hour_precision


class DayHourIntegrationTests(unittest.TestCase):
    def test_late_zi_uses_same_civil_day_under_zi_zheng(self):
        result = calculate_day_hour_pillars(date(2022, 10, 10), time(23, 59))
        self.assertEqual(result["effective_date"], "2022-10-10")
        self.assertEqual(result["day_pillar"], "丙申")
        self.assertEqual(result["hour_pillar"], "戊子")

    def test_early_zi_uses_new_civil_day_under_zi_zheng(self):
        result = calculate_day_hour_pillars(date(2022, 10, 11), time(0, 0))
        self.assertEqual(result["effective_date"], "2022-10-11")
        self.assertEqual(result["day_pillar"], "丁酉")
        self.assertEqual(result["hour_pillar"], "庚子")

    def test_branch_only_zi_resolves_with_known_civil_date_under_zi_zheng(self):
        result = resolve_day_hour_precision(date(2022, 10, 10), "branch", branch="子")
        self.assertEqual(result["day_pillar"], "丙申")
        self.assertEqual(result["hour_pillar"], "戊子")

    def test_unknown_time_retains_only_date_based_day_pillar(self):
        result = resolve_day_hour_precision(date(2022, 10, 10), "unknown")
        self.assertEqual(result["day_pillar"], "丙申")
        self.assertIsNone(result["hour_pillar"])

    def test_approximate_range_crossing_midnight_withholds_day_and_hour(self):
        result = resolve_day_hour_precision(date(2022, 10, 10), "approximate", time(23, 30), 30)
        self.assertIsNone(result["day_pillar"])
        self.assertIsNone(result["hour_pillar"])
        self.assertTrue(result["crosses_midnight"])

    def test_approximate_range_crossing_hour_boundary_withholds_hour_only(self):
        result = resolve_day_hour_precision(date(2022, 10, 10), "approximate", time(12, 45), 30)
        self.assertEqual(result["day_pillar"], "丙申")
        self.assertIsNone(result["hour_pillar"])
        self.assertTrue(result["crosses_hour_boundary"])

    def test_approximate_interval_starting_exactly_on_boundary_does_not_cross_backwards(self):
        result = resolve_day_hour_precision(date(2022, 10, 10), "approximate", time(13, 31), 31)
        self.assertEqual(result["day_pillar"], "丙申")
        self.assertEqual(result["hour_pillar"], "乙未")
        self.assertFalse(result["crosses_hour_boundary"])

    def test_second_precision_uncertainty_detects_hour_boundary(self):
        result = resolve_day_hour_precision(date(2022, 10, 10), "approximate", time(12, 59, 59), 1)
        self.assertIsNone(result["hour_pillar"])
        self.assertTrue(result["crosses_hour_boundary"])

    def test_zi_chu_is_an_explicit_alternative_not_default(self):
        zi_zheng = calculate_day_hour_pillars(date(2022, 10, 10), time(23, 0))
        zi_chu = calculate_day_hour_pillars(date(2022, 10, 10), time(23, 0), "zi_chu")
        self.assertEqual(zi_zheng["day_pillar"], "丙申")
        self.assertEqual(zi_chu["day_pillar"], "丁酉")


if __name__ == "__main__":
    unittest.main()
