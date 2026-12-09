# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Fact diff: candidate facts that were dropped, added, or changed."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))

import fact_diff  # noqa: E402


ORIGINAL = (
    "In 2024, Acme raised $5 million from Beta Corp. "
    "The report says \"growth was steady\" and cites https://example.com/data. "
    "Smith (2024) disagrees.\n"
)


class TestFactDiff(unittest.TestCase):
    def test_identical_text_has_no_diff(self) -> None:
        report = fact_diff.diff(ORIGINAL, ORIGINAL)
        self.assertTrue(report["ok"])
        self.assertEqual(report["dropped"], [])
        self.assertEqual(report["added"], [])
        self.assertEqual(report["changed"], [])

    def test_changed_number_is_reported(self) -> None:
        final = ORIGINAL.replace("$5 million", "$6 million")
        report = fact_diff.diff(ORIGINAL, final)
        self.assertFalse(report["ok"])
        self.assertTrue(any("5" in item or "6" in item for item in report["changed"]))

    def test_dropped_name_is_reported(self) -> None:
        final = ORIGINAL.replace("Beta Corp", "the company")
        report = fact_diff.diff(ORIGINAL, final)
        self.assertFalse(report["ok"])
        self.assertTrue(any("Beta" in item for item in report["dropped"]))

    def test_added_number_is_reported(self) -> None:
        final = ORIGINAL + "It now has 12 offices.\n"
        report = fact_diff.diff(ORIGINAL, final)
        self.assertFalse(report["ok"])
        self.assertTrue(any("12" in item for item in report["added"]))

    def test_changed_quote_is_reported(self) -> None:
        final = ORIGINAL.replace("growth was steady", "growth was strong")
        report = fact_diff.diff(ORIGINAL, final)
        self.assertFalse(report["ok"])
        self.assertTrue(report["changed"])

    def test_dropped_url_is_reported(self) -> None:
        final = ORIGINAL.replace("https://example.com/data", "")
        report = fact_diff.diff(ORIGINAL, final)
        self.assertFalse(report["ok"])
        self.assertTrue(any("example.com" in item for item in report["dropped"]))

    def test_synonym_rewrite_is_not_a_fact_change(self) -> None:
        final = ORIGINAL.replace("raised", "secured").replace("disagrees", "does not agree")
        report = fact_diff.diff(ORIGINAL, final)
        self.assertTrue(report["ok"], report)

    def test_removed_sentence_starter_is_not_a_name(self) -> None:
        report = fact_diff.diff(
            "Great question! The report is ready.\n",
            "The report is ready.\n",
        )
        self.assertTrue(report["ok"], report)

    def test_sentence_initial_name_is_still_tracked(self) -> None:
        report = fact_diff.diff(
            "Acme raised $5 million.\n",
            "The company raised $5 million.\n",
        )
        self.assertFalse(report["ok"], report)
        self.assertTrue(any("Acme" in item for item in report["dropped"]), report)

    # M2: spelled-out quantities are facts too.
    def test_changed_number_word_is_reported(self) -> None:
        report = fact_diff.diff(
            "It took two weeks to ship.\n",
            "It took three weeks to ship.\n",
        )
        self.assertFalse(report["ok"], report)
        self.assertTrue(
            any("two" in item and "three" in item for item in report["changed"]), report
        )

    def test_changed_spelled_out_magnitude_is_reported(self) -> None:
        report = fact_diff.diff(
            "It took one million dollars.\n",
            "It took two million dollars.\n",
        )
        self.assertFalse(report["ok"], report)

    def test_changed_count_word_is_reported(self) -> None:
        report = fact_diff.diff("We had one goal.\n", "We had two goals.\n")
        self.assertFalse(report["ok"], report)

    def test_unchanged_number_words_stay_ok(self) -> None:
        sentence = "Three people shipped two releases in one week.\n"
        report = fact_diff.diff(sentence, sentence)
        self.assertTrue(report["ok"], report)

    # Review 2: the guard must not cry wolf on ordinary prose edits.
    def test_standalone_one_is_not_a_quantity(self) -> None:
        report = fact_diff.diff("We had one goal.\n", "We had a goal.\n")
        self.assertTrue(report["ok"], report)

    def test_one_of_is_not_a_quantity(self) -> None:
        report = fact_diff.diff("One of the reasons is cost.\n", "A reason is cost.\n")
        self.assertTrue(report["ok"], report)

    def test_no_one_is_not_a_quantity(self) -> None:
        report = fact_diff.diff("No one knew the answer.\n", "Nobody knew the answer.\n")
        self.assertTrue(report["ok"], report)

    def test_sentence_initial_nobody_is_not_a_name(self) -> None:
        report = fact_diff.diff("No one knew the answer.\n", "Nobody knew the answer.\n")
        self.assertFalse(any("Nobody" in item for item in report["added"]), report)

    def test_sentence_initial_only_is_not_a_name(self) -> None:
        report = fact_diff.diff(
            "There is one thing that matters.\n",
            "Only one thing matters.\n",
        )
        self.assertFalse(any("Only" in item for item in report["added"]), report)

    def test_sentence_initial_both_is_not_a_name(self) -> None:
        report = fact_diff.diff(
            "The first and second attempts failed.\n",
            "Both attempts failed.\n",
        )
        self.assertFalse(any("Both" in item for item in report["added"]), report)

    # Markdown bold labels are formatting, not proper nouns.
    def test_bold_label_with_colon_inside_is_not_a_name(self) -> None:
        report = fact_diff.diff(
            "- **Throughput:** The queue improved.\n",
            "The queue improved.\n",
        )
        self.assertTrue(report["ok"], report)

    def test_bold_label_with_colon_after_is_not_a_name(self) -> None:
        report = fact_diff.diff(
            "- **Latency**: The queue improved.\n",
            "The queue improved.\n",
        )
        self.assertTrue(report["ok"], report)

    def test_bold_name_without_a_colon_is_still_tracked(self) -> None:
        report = fact_diff.diff(
            "We signed **Acme Corp** today.\n",
            "We signed a vendor today.\n",
        )
        self.assertFalse(report["ok"], report)
        self.assertTrue(any("Acme" in item for item in report["dropped"]), report)

    def test_sentence_initial_overall_is_not_a_name(self) -> None:
        report = fact_diff.diff("Overall, it worked.\n", "It worked.\n")
        self.assertTrue(report["ok"], report)


if __name__ == "__main__":
    unittest.main()
