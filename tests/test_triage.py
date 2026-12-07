import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "triage"))

from triage import bump_priority, classify, due_by, load_rules, triage_file  # noqa: E402

RULES = load_rules()
SAMPLE = Path(__file__).resolve().parents[1] / "data" / "sample_requests.csv"


class ClassifyTests(unittest.TestCase):
    def test_subpoena_goes_to_general_counsel_as_p0(self):
        d = classify("Subpoena received", "We were served a subpoena.", RULES)
        self.assertEqual(d["category"], "legal_notice")
        self.assertEqual(d["owner"], "General Counsel")
        self.assertEqual(d["priority"], "P0")
        self.assertTrue(d["escalate"])

    def test_privacy_request(self):
        d = classify("Delete my data", "Under GDPR please delete my personal data.", RULES)
        self.assertEqual(d["category"], "privacy_request")
        self.assertEqual(d["priority"], "P1")

    def test_urgency_bumps_priority_and_shortens_deadline(self):
        d = classify("Vendor MSA", "Please review the contract, urgent.", RULES)
        self.assertEqual(d["category"], "commercial_contract")
        self.assertEqual(d["priority"], "P1")  # P2 bumped to P1
        self.assertEqual(d["sla_hours"], 24)  # P1 deadline, not the P2 one

    def test_unmatched_request_needs_human_review(self):
        d = classify("Customer logo", "Can we use a customer's logo?", RULES)
        self.assertEqual(d["category"], "general_question")
        self.assertTrue(d["needs_human_review"])

    def test_multiple_categories_flagged_for_review(self):
        d = classify("NDA and DPA", "We need an NDA and a DPA.", RULES)
        self.assertTrue(d["needs_human_review"])

    def test_whole_word_matching_avoids_false_hits(self):
        # "contractor" must not be read as "contract".
        d = classify("Hiring a contractor", "Question about a new contractor.", RULES)
        self.assertNotEqual(d["category"], "commercial_contract")


class HelperTests(unittest.TestCase):
    def test_bump_never_above_p0(self):
        self.assertEqual(bump_priority("P0"), "P0")
        self.assertEqual(bump_priority("P3"), "P2")

    def test_due_by(self):
        self.assertEqual(due_by("2026-12-07T09:00", 4), "2026-12-07T13:00")

    def test_queue_is_sorted_most_urgent_first(self):
        results = triage_file(SAMPLE, RULES)
        self.assertEqual(results[0]["priority"], "P0")
        priorities = [r["priority"] for r in results]
        self.assertEqual(priorities, sorted(priorities))


if __name__ == "__main__":
    unittest.main()
