import unittest
from datetime import date, datetime, timezone, time

from engine.bazi_uncertainty import year_month_pillars_for_precision
from engine.solar_terms import SolarTermEvent


UTC = timezone.utc


class YearMonthIntervalTests(unittest.TestCase):
    def setUp(self):
        self.events = [
            SolarTermEvent("立春", 315, "jie", "寅", datetime(2022, 2, 4, 0, 0, tzinfo=UTC)),
            SolarTermEvent("驚蟄", 345, "jie", "卯", datetime(2022, 3, 5, 14, 0, tzinfo=UTC)),
            SolarTermEvent("清明", 15, "jie", "辰", datetime(2022, 4, 4, 14, 0, tzinfo=UTC)),
        ]

    def test_unknown_time_reports_both_pairs_when_jie_falls_on_birth_date(self):
        result = year_month_pillars_for_precision(
            date(2022, 3, 5), "unknown", self.events, "Asia/Taipei"
        )
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(
            result["possible_pairs"],
            [
                {"year_pillar": "壬寅", "month_pillar": "壬寅"},
                {"year_pillar": "壬寅", "month_pillar": "癸卯"},
            ],
        )
        self.assertEqual(result["jie_boundaries_in_interval"][0]["term_name"], "驚蟄")

    def test_branch_interval_outside_jie_boundary_is_determinate(self):
        result = year_month_pillars_for_precision(
            date(2022, 3, 5), "branch", self.events, "Asia/Taipei", branch="戌"
        )
        self.assertEqual(result["status"], "determinate")
        self.assertEqual(result["possible_pairs"], [{"year_pillar": "壬寅", "month_pillar": "壬寅"}])

    def test_branch_interval_containing_jie_boundary_reports_both_pairs(self):
        result = year_month_pillars_for_precision(
            date(2022, 3, 5), "branch", self.events, "Asia/Taipei", branch="亥"
        )
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(len(result["possible_pairs"]), 2)

    def test_approximate_interval_containing_jie_boundary_reports_both_pairs(self):
        result = year_month_pillars_for_precision(
            date(2022, 3, 5), "approximate", self.events, "Asia/Taipei",
            local_time=time(21, 45), uncertainty_minutes=30,
        )
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(len(result["possible_pairs"]), 2)

    def test_approximate_interval_without_jie_boundary_is_determinate(self):
        result = year_month_pillars_for_precision(
            date(2022, 3, 5), "approximate", self.events, "Asia/Taipei",
            local_time=time(19, 0), uncertainty_minutes=30,
        )
        self.assertEqual(result["status"], "determinate")
        self.assertEqual(len(result["possible_pairs"]), 1)

    def test_unknown_time_on_date_without_jie_is_determinate(self):
        result = year_month_pillars_for_precision(
            date(2022, 3, 4), "unknown", self.events, "Asia/Taipei"
        )
        self.assertEqual(result["status"], "determinate")
        self.assertEqual(len(result["possible_pairs"]), 1)

    def test_dst_fold_without_jie_boundary_keeps_single_pair(self):
        result = year_month_pillars_for_precision(
            date(2022, 11, 6), "unknown", self.events, "America/New_York"
        )
        self.assertEqual(result["status"], "determinate")
        self.assertEqual(len(result["possible_pairs"]), 1)

    def test_skipped_civil_date_has_no_valid_local_time(self):
        events = [
            SolarTermEvent("立春", 315, "jie", "寅", datetime(2011, 2, 4, 0, 0, tzinfo=UTC)),
            SolarTermEvent("大雪", 255, "jie", "子", datetime(2011, 12, 7, 0, 0, tzinfo=UTC)),
        ]
        result = year_month_pillars_for_precision(
            date(2011, 12, 30), "unknown", events, "Pacific/Apia"
        )
        self.assertEqual(result["status"], "no_valid_local_time")
        self.assertEqual(result["possible_pairs"], [])


if __name__ == "__main__":
    unittest.main()
