"""Golden-vector tests for candidate HOUR-PILLAR-WUSHUDUN-001."""
import json
import unittest
from datetime import time
from pathlib import Path

from engine.hour_pillar import (
    BRANCHES, STEMS, ZI_START_STEM_BY_DAY_STEM,
    branch_for_local_time, hour_pillar, hour_pillar_for_time,
)

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "hour_pillar_wushudun_v0.1.json"


class HourPillarWuShuDunGoldenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with FIXTURE_PATH.open("r", encoding="utf-8") as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_fixture_contains_all_120_day_stem_branch_combinations(self):
        vectors = self.fixture["vectors"]
        self.assertEqual(len(vectors), 120)
        keys = {(v["day_stem"], v["hour_branch"]) for v in vectors}
        self.assertEqual(len(keys), 120)
        self.assertEqual(keys, {(stem, branch) for stem in STEMS for branch in BRANCHES})

    def test_all_120_fixed_vectors_match_engine(self):
        for vector in self.fixture["vectors"]:
            with self.subTest(case_id=vector["case_id"]):
                self.assertEqual(hour_pillar(vector["day_stem"], vector["hour_branch"]),
                                 vector["expected_hour_pillar"])

    def test_five_rat_zi_hour_starting_stems(self):
        expected = {
            "甲": "甲", "己": "甲", "乙": "丙", "庚": "丙",
            "丙": "戊", "辛": "戊", "丁": "庚", "壬": "庚",
            "戊": "壬", "癸": "壬",
        }
        self.assertEqual(ZI_START_STEM_BY_DAY_STEM, expected)
        for day_stem, zi_stem in expected.items():
            with self.subTest(day_stem=day_stem):
                self.assertEqual(hour_pillar(day_stem, "子"), zi_stem + "子")

    def test_each_day_stem_advances_stem_once_per_branch(self):
        for day_stem in STEMS:
            actual = [hour_pillar(day_stem, branch)[0] for branch in BRANCHES]
            start_index = STEMS.index(ZI_START_STEM_BY_DAY_STEM[day_stem])
            expected = [STEMS[(start_index + i) % 10] for i in range(12)]
            with self.subTest(day_stem=day_stem):
                self.assertEqual(actual, expected)

    def test_local_civil_hour_to_branch_boundaries(self):
        cases = [
            (time(0, 0), "子"), (time(0, 59, 59), "子"),
            (time(1, 0), "丑"), (time(2, 59, 59), "丑"),
            (time(3, 0), "寅"), (time(22, 59, 59), "亥"),
            (time(23, 0), "子"), (time(23, 59, 59), "子"),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(branch_for_local_time(value), expected)

    def test_time_wrapper_uses_supplied_effective_day_stem(self):
        self.assertEqual(hour_pillar_for_time("甲", time(23, 30)), "甲子")
        self.assertEqual(hour_pillar_for_time("己", time(0, 30)), "甲子")
        self.assertEqual(hour_pillar_for_time("乙", time(1, 30)), "丁丑")

    def test_invalid_day_stems_and_branches_are_rejected(self):
        for day_stem in ("子", "", None):
            with self.subTest(day_stem=day_stem):
                with self.assertRaises(ValueError):
                    hour_pillar(day_stem, "子")
        for branch in ("甲", "", None):
            with self.subTest(branch=branch):
                with self.assertRaises(ValueError):
                    hour_pillar("甲", branch)

    def test_fixture_documents_unresolved_source_transcription(self):
        notes = " ".join(source["transcription_note"] for source in self.fixture["source_basis"])
        self.assertIn("甲巳", notes)
        self.assertIn("甲己", notes)
        self.assertIn("不構成獨立起源證據", notes)


if __name__ == "__main__":
    unittest.main()
