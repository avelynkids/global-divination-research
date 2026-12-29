"""Golden-vector tests for DAY-BOUNDARY-ZI-ZHENG-001.

The suite validates the selected product policy separately from timezone
normalization. No historical-school claim is inferred from passing tests.
"""
import json
import unittest
from datetime import date, datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from engine.birth_time import (
    local_birth_datetime_to_utc,
    timezone_database_version,
)
from engine.day_boundary import effective_day_date, hour_branch


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "day_boundary_zi_zheng_v0.1.json"


class DayBoundaryGoldenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with FIXTURE_PATH.open("r", encoding="utf-8") as handle:
            cls.fixture = json.load(handle)

    def test_fixed_day_boundary_vectors(self):
        for vector in self.fixture["vectors"]:
            with self.subTest(case_id=vector["case_id"]):
                local_date = date.fromisoformat(vector["local_date"])
                local_time = time.fromisoformat(vector["local_time"])
                self.assertEqual(
                    effective_day_date(local_date, local_time, "zi_zheng").isoformat(),
                    vector["expected_effective_date"],
                )
                self.assertEqual(hour_branch(local_time), vector["expected_hour_branch"])
                self.assertEqual(
                    effective_day_date(local_date, local_time, "zi_chu").isoformat(),
                    vector["expected_zi_chu_date"],
                )

    def test_midnight_changes_day_but_not_zi_hour_branch(self):
        before_date = date(2024, 1, 1)
        after_date = date(2024, 1, 2)
        before_time = time(23, 59, 59)
        after_time = time(0, 0, 0)

        self.assertEqual(effective_day_date(before_date, before_time), before_date)
        self.assertEqual(effective_day_date(after_date, after_time), after_date)
        self.assertEqual(hour_branch(before_time), "子")
        self.assertEqual(hour_branch(after_time), "子")

    def test_zi_chu_is_separate_and_does_not_change_zi_zheng_default(self):
        local_date = date(2024, 1, 1)
        late_zi = time(23, 30, 0)
        self.assertEqual(effective_day_date(local_date, late_zi), local_date)
        self.assertEqual(
            effective_day_date(local_date, late_zi, "zi_chu"),
            date(2024, 1, 2),
        )

    def test_day_boundary_requires_birthplace_local_wall_time(self):
        # The same UTC instant is Jan 2 in Taipei but Jan 1 in Los Angeles.
        instant = datetime(2024, 1, 1, 16, 30, tzinfo=timezone.utc)
        taipei = instant.astimezone(ZoneInfo("Asia/Taipei"))
        los_angeles = instant.astimezone(ZoneInfo("America/Los_Angeles"))

        self.assertEqual(taipei.date(), date(2024, 1, 2))
        self.assertEqual(los_angeles.date(), date(2024, 1, 1))
        self.assertEqual(
            effective_day_date(taipei.date(), taipei.timetz().replace(tzinfo=None)),
            date(2024, 1, 2),
        )
        self.assertEqual(
            effective_day_date(los_angeles.date(), los_angeles.timetz().replace(tzinfo=None)),
            date(2024, 1, 1),
        )

    def test_timezone_conversion_golden_vectors(self):
        for vector in self.fixture["timezone_cases"]:
            with self.subTest(case_id=vector["case_id"]):
                local_date = date.fromisoformat(vector["local_date"])
                local_time = time.fromisoformat(vector["local_time"])
                utc_value = local_birth_datetime_to_utc(
                    local_date,
                    local_time,
                    vector["zone"],
                    fold=vector.get("fold"),
                )
                self.assertEqual(utc_value.isoformat(), vector["expected_utc"])
                local_round_trip = utc_value.astimezone(ZoneInfo(vector["zone"]))
                self.assertEqual(local_round_trip.date().isoformat(), vector["expected_local_date"])
                self.assertEqual(
                    effective_day_date(local_round_trip.date(), local_round_trip.timetz().replace(tzinfo=None)).isoformat(),
                    vector["expected_effective_date"],
                )

    def test_nonexistent_and_ambiguous_local_times_are_rejected(self):
        for vector in self.fixture["invalid_cases"]:
            with self.subTest(case_id=vector["case_id"]):
                with self.assertRaises(ValueError):
                    local_birth_datetime_to_utc(
                        date.fromisoformat(vector["local_date"]),
                        time.fromisoformat(vector["local_time"]),
                        vector["zone"],
                    )

    def test_dst_fold_choices_are_distinct_instants_but_same_local_day(self):
        local_date = date(2024, 11, 3)
        local_time = time(1, 30)
        earlier = local_birth_datetime_to_utc(
            local_date, local_time, "America/New_York", fold=0
        )
        later = local_birth_datetime_to_utc(
            local_date, local_time, "America/New_York", fold=1
        )
        self.assertNotEqual(earlier, later)
        self.assertEqual(earlier.astimezone(ZoneInfo("America/New_York")).date(), local_date)
        self.assertEqual(later.astimezone(ZoneInfo("America/New_York")).date(), local_date)

    def test_tzdb_version_is_available_for_execution_trace(self):
        self.assertTrue(timezone_database_version())

    def test_invalid_rule_and_input_types_are_rejected(self):
        with self.assertRaises(ValueError):
            effective_day_date(date(2024, 1, 1), time(12), "unrecognized")
        with self.assertRaises(TypeError):
            effective_day_date(datetime(2024, 1, 1, 12), time(12))
        with self.assertRaises(TypeError):
            hour_branch("23:00")


if __name__ == "__main__":
    unittest.main()
