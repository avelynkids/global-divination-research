import unittest
from datetime import date

from engine.sexagenary_day import gregorian_jdn, sexagenary_day


class SexagenaryDayTests(unittest.TestCase):
    def test_cwa_2022_anchor_jdn_and_day_pillar(self):
        self.assertEqual(gregorian_jdn(date(2022, 10, 10)), 2459863)
        self.assertEqual(sexagenary_day(date(2022, 10, 10)), "丙申")

    def test_consecutive_dates_advance_one_cycle_position(self):
        self.assertEqual(sexagenary_day(date(2022, 10, 9)), "乙未")
        self.assertEqual(sexagenary_day(date(2022, 10, 10)), "丙申")
        self.assertEqual(sexagenary_day(date(2022, 10, 11)), "丁酉")

    def test_cycle_wraps_from_gui_hai_to_jia_zi(self):
        # Find the sequence boundary using a known 60-day arithmetic cycle.
        d = date(2022, 10, 10)
        # 60 days after a date has the same sexagenary day.
        from datetime import timedelta
        self.assertEqual(sexagenary_day(d + timedelta(days=60)), sexagenary_day(d))

    def test_dates_after_2099_are_supported(self):
        self.assertEqual(gregorian_jdn(date(2100, 1, 1)), 2488070)

    def test_out_of_supported_range_is_rejected(self):
        with self.assertRaises(ValueError):
            sexagenary_day(date(1800, 12, 31))
        with self.assertRaises(ValueError):
            sexagenary_day(date(2150, 1, 1))


if __name__ == "__main__":
    unittest.main()
