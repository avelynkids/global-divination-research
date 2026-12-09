import unittest
from datetime import date, time

from engine.bazi_day_hour import calculate_day_hour_pillars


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

    def test_zi_chu_is_an_explicit_alternative_not_default(self):
        zi_zheng = calculate_day_hour_pillars(date(2022, 10, 10), time(23, 0))
        zi_chu = calculate_day_hour_pillars(date(2022, 10, 10), time(23, 0), "zi_chu")
        self.assertEqual(zi_zheng["day_pillar"], "丙申")
        self.assertEqual(zi_chu["day_pillar"], "丁酉")


if __name__ == "__main__":
    unittest.main()
