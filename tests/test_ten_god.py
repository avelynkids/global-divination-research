import json
import unittest
from pathlib import Path

from engine.ten_god import STEMS, ten_god

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "data" / "ten_god_mapping.json").open(encoding="utf-8") as f:
    MAPPING = json.load(f)


class TenGodMappingTests(unittest.TestCase):
    def test_all_100_pairs_match_acceptance_matrix(self):
        self.assertEqual(len(MAPPING["entries"]), 100)
        for entry in MAPPING["entries"]:
            with self.subTest(day_master=entry["day_master"], target=entry["target_stem"]):
                self.assertEqual(
                    ten_god(entry["day_master"], entry["target_stem"]),
                    entry["ten_god"],
                )

    def test_each_day_master_has_ten_valid_results(self):
        for stem in STEMS:
            with self.subTest(day_master=stem):
                results = [
                    ten_god(stem, target)
                    for target in STEMS
                ]
                self.assertEqual(len(results), 10)
                self.assertEqual(len(set(results)), 10)

    def test_invalid_day_master_is_rejected(self):
        for value in ("", "甲木", "子", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ten_god(value, "甲")

    def test_invalid_target_is_rejected(self):
        for value in ("", "甲木", "子", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ten_god("甲", value)


if __name__ == "__main__":
    unittest.main()
