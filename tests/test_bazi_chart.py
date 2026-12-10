import unittest
from datetime import date, datetime, time, timezone

from engine.bazi_chart import calculate_four_pillars
from engine.solar_terms import SolarTermEvent

UTC = timezone.utc


class FourPillarIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.events = [
            SolarTermEvent("立春",315,"jie","寅",datetime(2026,2,3,20,2,tzinfo=UTC)),
            SolarTermEvent("立春",315,"jie","寅",datetime(2025,2,3,14,0,tzinfo=UTC)),
            SolarTermEvent("驚蟄",345,"jie","卯",datetime(2026,3,5,2,0,tzinfo=UTC)),
            SolarTermEvent("小寒",285,"jie","丑",datetime(2026,1,5,3,0,tzinfo=UTC)),
            SolarTermEvent("大雪",255,"jie","子",datetime(2025,12,7,9,0,tzinfo=UTC)),
        ]

    def test_birth_before_and_at_lichun_uses_different_year_and_month(self):
        before = calculate_four_pillars(date(2026,2,4),time(4,1),"Asia/Hong_Kong",self.events)
        at = calculate_four_pillars(date(2026,2,4),time(4,3),"Asia/Hong_Kong",self.events)
        self.assertEqual((before["year_pillar"],before["month_pillar"]),("乙巳","己丑"))
        self.assertEqual((at["year_pillar"],at["month_pillar"]),("丙午","庚寅"))
        self.assertEqual(at["day_pillar"],"己酉")
        self.assertEqual(at["hour_pillar"],"丙寅")
        self.assertEqual(at["calculation_status"],"candidate_partial_validation_not_full_year_acceptance")

    def test_local_timezone_is_normalized_to_utc_for_term_comparison(self):
        result = calculate_four_pillars(date(2026,2,4),time(4,2),"Asia/Hong_Kong",self.events)
        self.assertEqual(result["birth_instant_utc"],"2026-02-03T20:02:00+00:00")
        self.assertEqual(result["day_boundary_rule"],"zi_zheng")


if __name__ == "__main__":
    unittest.main()
