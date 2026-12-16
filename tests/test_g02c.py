import unittest

from engine.g02c import G02CInput, evaluate_g02c


class G02CContractTests(unittest.TestCase):
    def valid_input(self, **overrides):
        values = {
            "day_master": "癸",
            "month_branch": "未",
            "visible_stems": ("乙", "己"),
            "source_relation": "殺與食相剋；相剋而得其當，亦兩相得",
            "witness_id": "NLC416-11jh010455-35296",
            "case_id": "G02C-NLC-PURE-003",
            "case_origin": "other_edition",
            "printed_page": "二十四",
            "pdf_page_1_based": 33,
            "transcription_status": "machine_supported",
        }
        values.update(overrides)
        return G02CInput(**values)

    def test_valid_source_case_is_not_misreported_as_calculated(self):
        result = evaluate_g02c(self.valid_input())
        self.assertEqual(result.status, "not_implemented")
        self.assertIsNone(result.classification)
        self.assertEqual(result.candidate_classifications, ())

    def test_uncertain_transcription_blocks_evaluation(self):
        result = evaluate_g02c(
            self.valid_input(transcription_status="machine_uncertain")
        )
        self.assertEqual(result.status, "insufficient_source")
        self.assertIsNone(result.classification)

    def test_missing_chart_facts_are_explicit(self):
        result = evaluate_g02c(self.valid_input(visible_stems=()))
        self.assertEqual(result.status, "insufficient_input")
        self.assertIsNone(result.classification)
        self.assertIn("缺少：visible_stems", result.uncertainties)

    def test_missing_page_locator_blocks_evaluation(self):
        result = evaluate_g02c(self.valid_input(printed_page=None))
        self.assertEqual(result.status, "insufficient_source")
        self.assertEqual(result.reason_codes, ("SOURCE_LOCATOR_INCOMPLETE",))

    def test_other_edition_is_not_relabelled_as_ntl(self):
        result = evaluate_g02c(self.valid_input())
        self.assertEqual(result.trace[0]["case_origin"], "other_edition")
        self.assertEqual(result.source_refs, ("NLC416-11jh010455-35296",))

    def test_candidate_rule_ids_do_not_activate_unimplemented_rules(self):
        result = evaluate_g02c(
            self.valid_input(), approved_rule_ids=("G02C-P03",)
        )
        self.assertEqual(result.status, "not_implemented")
        self.assertIsNone(result.classification)

    def test_output_is_deterministic_and_json_friendly(self):
        facts = self.valid_input()
        first = evaluate_g02c(facts).to_dict()
        second = evaluate_g02c(facts).to_dict()
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "not_implemented")
        self.assertIsNone(first["classification"])

    def test_invalid_case_origin_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_g02c(self.valid_input(case_origin="ntl_primary_scan"))


if __name__ == "__main__":
    unittest.main()
