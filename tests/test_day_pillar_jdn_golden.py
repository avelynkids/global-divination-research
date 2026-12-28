"""Golden-vector and independent-oracle tests for DAY-PILLAR-JDN-001.

The oracle deliberately uses datetime.date.toordinal(), not the arithmetic
formula implemented by engine.sexagenary_day.gregorian_jdn().
"""
import json
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

from engine.sexagenary_day import gregorian_jdn, sexagenary_day


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "day_pillar_jdn_v0.1.json"
JDN_FROM_ORDINAL_OFFSET = 1_721_425


def independent_gregorian_jdn(value: date) -> int:
    """Convert proleptic Gregorian date using the ordinal epoch relationship.

    Python ordinal 1 is 0001-01-01; that date's integer JDN is 1721426.
    This is an independent calculation path from the engine's month/year
    arithmetic formula. It is a software cross-check, not a historical source.
    """
    if not isinstance(value, date) or isinstance(value, datetime):
        raise TypeError("value must be datetime.date")
    return value.toordinal() + JDN_FROM_ORDINAL_OFFSET


class DayPillarJdnGoldenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with FIXTURE_PATH.open("r", encoding="utf-8") as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_fixture_vectors_match_engine_and_independent_oracle(self):
        for vector in self.fixture["vectors"]:
            with self.subTest(case_id=vector["case_id"]):
                value = date.fromisoformat(vector["date"])
                self.assertEqual(
                    gregorian_jdn(value),
                    vector["expected_jdn"],
                    "engine JDN differs from fixed golden value",
                )
                self.assertEqual(
                    independent_gregorian_jdn(value),
                    vector["expected_jdn"],
                    "independent ordinal oracle differs from fixed golden value",
                )
                self.assertEqual(
                    sexagenary_day(value),
                    vector["expected_day"],
                    "sexagenary day differs from fixed golden value",
                )

    def test_cwa_anchor_is_explicitly_present(self):
        anchors = [
            vector
            for vector in self.fixture["vectors"]
            if vector["case_id"] == "DP-JDN-002"
        ]
        self.assertEqual(len(anchors), 1)
        self.assertEqual(anchors[0]["date"], "2022-10-10")
        self.assertEqual(anchors[0]["expected_jdn"], 2459863)
        self.assertEqual(anchors[0]["expected_day"], "丙申")
        self.assertEqual(anchors[0]["expected_basis"], "direct_CWA_anchor")

    def test_full_sexagenary_cycle_matches_static_expected_sequence(self):
        cycle = self.fixture["cycle_check"]
        start = date.fromisoformat(cycle["start_date"])
        expected = cycle["expected_days"]
        self.assertEqual(len(expected), 60)

        actual = [sexagenary_day(start + timedelta(days=i)) for i in range(60)]
        self.assertEqual(actual, expected)
        self.assertEqual(sexagenary_day(start + timedelta(days=60)), expected[0])
        self.assertEqual(expected[-1], "乙未")
        self.assertEqual(expected[0], "丙申")

    def test_jdn_advances_by_one_across_leap_and_century_boundaries(self):
        pairs = [
            (date(1900, 2, 28), date(1900, 3, 1)),
            (date(2000, 2, 28), date(2000, 2, 29)),
            (date(2000, 2, 29), date(2000, 3, 1)),
            (date(2024, 2, 28), date(2024, 2, 29)),
            (date(2024, 2, 29), date(2024, 3, 1)),
        ]
        for before, after in pairs:
            with self.subTest(before=before, after=after):
                self.assertEqual(gregorian_jdn(after), gregorian_jdn(before) + 1)
                self.assertEqual(
                    independent_gregorian_jdn(after),
                    independent_gregorian_jdn(before) + 1,
                )

    def test_supported_range_edges_and_out_of_range_rejection(self):
        self.assertEqual(gregorian_jdn(date(1801, 1, 1)), 2378862)
        self.assertEqual(gregorian_jdn(date(2149, 12, 31)), 2506331)
        with self.assertRaises(ValueError):
            gregorian_jdn(date(1800, 12, 31))
        with self.assertRaises(ValueError):
            gregorian_jdn(date(2150, 1, 1))

    def test_invalid_input_types_are_rejected(self):
        with self.assertRaises(TypeError):
            gregorian_jdn(datetime(2022, 10, 10, 12, 0))
        with self.assertRaises(TypeError):
            independent_gregorian_jdn(datetime(2022, 10, 10, 12, 0))


if __name__ == "__main__":
    unittest.main()
