import unittest
from datetime import time

from engine.hour_pillar import branch_for_local_time, hour_pillar, hour_pillar_for_time


class HourPillarTests(unittest.TestCase):
    def test_five_rat_day_stem_starting_rules(self):
        expected = {
            "甲": "甲子", "己": "甲子",
            "乙": "丙子", "庚": "丙子",
            "丙": "戊子", "辛": "戊子",
            "丁": "庚子", "壬": "庚子",
            "戊": "壬子", "癸": "壬子",
        }
        for day_stem, pillar in expected.items():
            with self.subTest(day_stem=day_stem):
                self.assertEqual(hour_pillar(day_stem, "子"), pillar)

    def test_branch_advances_stem_sequentially(self):
        self.assertEqual(hour_pillar("甲", "丑"), "乙丑")
        self.assertEqual(hour_pillar("丙", "午"), "甲午")

    def test_clock_time_to_branch_boundaries(self):
        cases = [
            (time(0, 59), "子"), (time(1, 0), "丑"),
            (time(2, 59), "丑"), (time(3, 0), "寅"),
            (time(21, 0), "亥"), (time(22, 59), "亥"),
            (time(23, 0), "子"),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(branch_for_local_time(value), expected)

    def test_2022_october_10_noon_cross_check(self):
        self.assertEqual(hour_pillar_for_time("丙", time(12, 0)), "甲午")

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            hour_pillar("子", "子")
        with self.assertRaises(ValueError):
            hour_pillar("甲", "寅木")


if __name__ == "__main__":
    unittest.main()
