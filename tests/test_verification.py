import unittest

from optimus import verify_readback
from optimus.verification import FieldCheck, ParseIssue


class VerificationTests(unittest.TestCase):
    def test_flight_level_and_vertical_action_normalization(self):
        result = verify_readback(" CLIMB to flight level tree fife zero. ", "Climbing FL350")
        self.assertEqual(result.status, "verified")
        self.assertEqual(result.checks, (
            FieldCheck("flight_level", "350", "350", "match"),
            FieldCheck("vertical_instruction", "climb", "climb", "match"),
        ))

    def test_reversed_vertical_action(self):
        result = verify_readback("Climb FL152", "Descend FL152")
        self.assertEqual(result.status, "discrepancy")
        self.assertIn(FieldCheck("vertical_instruction", "climb", "descend", "mismatch"),
                      result.checks)

    def test_heading_and_turn_are_separate_checks(self):
        result = verify_readback("Turn right heading zero niner zero", "Left heading 095")
        self.assertEqual(result.status, "discrepancy")
        self.assertEqual(result.checks, (
            FieldCheck("heading", "090", "095", "mismatch"),
            FieldCheck("turn", "right", "left", "mismatch"),
        ))

    def test_runway_designators_normalize_to_two_digits(self):
        result = verify_readback("Runway seven left, cleared for take-off",
                                 "Runway 07L cleared for takeoff")
        self.assertEqual(result.status, "verified")
        self.assertIn(FieldCheck("runway", "07", "07", "match"), result.checks)

    def test_runway_number_and_action_mismatches(self):
        result = verify_readback("Runway 04R, line-up and wait",
                                 "Runway 05R cleared for takeoff")
        self.assertEqual(result.status, "discrepancy")
        self.assertIn(FieldCheck("runway", "04", "05", "mismatch"), result.checks)
        self.assertIn(
            FieldCheck("runway_instruction", "line_up_and_wait", "takeoff", "mismatch"),
            result.checks,
        )

    def test_missing_runway_suffix(self):
        result = verify_readback("Runway 21R cleared to land", "Runway 21 cleared to land")
        self.assertEqual(result.status, "incomplete")
        self.assertIn(FieldCheck("runway_side", "r", None, "missing"), result.checks)

    def test_omitted_field_is_distinct_from_mismatch(self):
        result = verify_readback("Maintain FL175; heading 122", "Maintain FL185")
        self.assertEqual(result.status, "discrepancy")
        self.assertIn(FieldCheck("flight_level", "175", "185", "mismatch"), result.checks)
        self.assertIn(FieldCheck("heading", "122", None, "missing"), result.checks)

    def test_acknowledgments_do_not_verify_fields(self):
        for acknowledgment in ("Roger.", "WILCO"):
            with self.subTest(acknowledgment=acknowledgment):
                result = verify_readback("Fly heading 140", acknowledgment)
                self.assertEqual(result.status, "incomplete")
                self.assertEqual(result.checks, (FieldCheck("heading", "140", None, "missing"),))

    def test_multi_clause_fields_match_independent_of_order(self):
        result = verify_readback("Maintain FL175; heading 122", "Heading 122; maintaining FL175")
        self.assertEqual(result.status, "verified")
        self.assertEqual(len(result.checks), 3)

    def test_pilot_only_field_blocks_verification(self):
        result = verify_readback("Heading 100", "Heading 100; maintain FL250")
        self.assertEqual(result.status, "unsupported")
        self.assertIn(FieldCheck("flight_level", None, "250", "unexpected"), result.checks)

    def test_partial_parse_cannot_verify_the_pair(self):
        result = verify_readback("Heading 100; reduce speed 210", "Heading 100")
        self.assertEqual(result.status, "unsupported")
        self.assertEqual(result.checks, ())
        self.assertEqual(result.issues, (
            ParseIssue("controller", "reduce speed 210", "unrecognized_clause"),
        ))

    def test_pilot_qualifier_cannot_be_silently_ignored(self):
        result = verify_readback("Heading 100", "Unable heading 100")
        self.assertEqual(result.status, "unsupported")
        self.assertEqual(result.issues, (
            ParseIssue("pilot", "Unable heading 100", "unrecognized_clause"),
        ))

    def test_repeated_field_is_ambiguous(self):
        result = verify_readback("Heading 100", "Heading 100; heading 110")
        self.assertEqual(result.status, "unsupported")
        self.assertEqual(result.issues, (ParseIssue("pilot", "heading 110", "repeated_field"),))

    def test_out_of_range_values_are_unsupported(self):
        for controller in ("Heading 000", "Heading 361", "Runway 37", "Runway 00"):
            with self.subTest(controller=controller):
                self.assertEqual(verify_readback(controller, controller).status, "unsupported")

    def test_blank_transcript_is_invalid(self):
        with self.assertRaisesRegex(ValueError, "Both transcripts must contain text"):
            verify_readback("Heading 100", "   ")


if __name__ == "__main__":
    unittest.main()
