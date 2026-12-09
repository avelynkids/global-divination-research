import unittest
from datetime import date, time

from engine.day_boundary import effective_day_date, hour_branch


class DayBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.day = date(2024, 1, 1)
        self.next_day = date(2024, 1, 2)

    def test_zi_zheng_keeps_2300_and_2359_on_civil_date(self):
        self.assertEqual(effective_day_date(self.day, time(23, 0)), self.day)
        self.assertEqual(effective_day_date(self.day, time(23, 59)), self.day)

    def test_zi_zheng_midnight_uses_new_input_civil_date(self):
        self.assertEqual(effective_day_date(self.next_day, time(0, 0)), self.next_day)
        self.assertEqual(effective_day_date(self.next_day, time(0, 1)), self.next_day)

    def test_zi_chu_assigns_2300_onward_to_next_day(self):
        self.assertEqual(effective_day_date(self.day, time(22, 59), "zi_chu"), self.day)
        self.assertEqual(effective_day_date(self.day, time(23, 0), "zi_chu"), self.next_day)
        self.assertEqual(effective_day_date(self.day, time(23, 59), "zi_chu"), self.next_day)

    def test_hour_branch_zi_spans_midnight(self):
        self.assertEqual(hour_branch(time(22, 59)), "亥")
        self.assertEqual(hour_branch(time(23, 0)), "子")
        self.assertEqual(hour_branch(time(0, 59)), "子")
        self.assertEqual(hour_branch(time(1, 0)), "丑")

    def test_unknown_rule_is_rejected(self):
        with self.assertRaises(ValueError):
            effective_day_date(self.day, time(12, 0), "unknown")


if __name__ == "__main__":
    unittest.main()
