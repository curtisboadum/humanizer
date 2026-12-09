# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Surface scanner: deterministic candidates for the 26 patterns."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))

import surface_scan  # noqa: E402


SLOP = """Great question! Here is an overview.

It's not just a tool, it's a statement. Let's dive into the details.

The policy — announced without warning — affects thousands.

A "quoted" phrase and a \u201ccurly\u201d one.

This is a crucial and pivotal moment, a testament to the vibrant landscape.
"""


class TestSurfaceScan(unittest.TestCase):
    def test_detects_chatbot_residue(self) -> None:
        findings = surface_scan.scan(SLOP)
        patterns = {f["pattern"] for f in findings}
        self.assertIn("chatbot_residue", patterns)

    def test_detects_not_x_but_y(self) -> None:
        findings = surface_scan.scan(SLOP)
        patterns = {f["pattern"] for f in findings}
        self.assertIn("not_x_but_y", patterns)

    def test_detects_staged_run_up(self) -> None:
        findings = surface_scan.scan(SLOP)
        patterns = {f["pattern"] for f in findings}
        self.assertIn("staged_run_up", patterns)

    def test_detects_em_dash(self) -> None:
        findings = surface_scan.scan(SLOP)
        patterns = {f["pattern"] for f in findings}
        self.assertIn("em_dash", patterns)

    def test_detects_curly_quote(self) -> None:
        findings = surface_scan.scan(SLOP)
        patterns = {f["pattern"] for f in findings}
        self.assertIn("curly_quote", patterns)

    def test_detects_stock_word_cluster(self) -> None:
        findings = surface_scan.scan(SLOP)
        patterns = {f["pattern"] for f in findings}
        self.assertIn("stock_words", patterns)

    def test_clean_text_has_no_findings(self) -> None:
        findings = surface_scan.scan("The report is due Friday. The team met on Tuesday.")
        self.assertEqual(findings, [])

    # A scanner that returns [] for everything is green on every negative case
    # in this file, so the clean case is paired with a positive control.
    def test_the_same_sentence_reports_a_finding_when_one_is_present(self) -> None:
        findings = surface_scan.scan("The team met \u2014 on Tuesday.")
        self.assertEqual([item["pattern"] for item in findings], ["em_dash"])

    def test_the_known_dirty_fixture_is_actually_dirty(self) -> None:
        findings = surface_scan.scan(SLOP)
        self.assertGreaterEqual(
            len(findings), 4, "the scanner found nothing in the known-slop fixture"
        )

    def test_scan_reports_line_numbers(self) -> None:
        findings = surface_scan.scan("Line one.\n\nA dash — here.\n")
        dash = [f for f in findings if f["pattern"] == "em_dash"]
        self.assertTrue(dash)
        self.assertEqual(dash[0]["line"], 3)

    def test_fenced_code_is_not_scanned(self) -> None:
        text = (
            "# Notes\n\n"
            "```python\n"
            "# Great question! Let's delve into the vibrant landscape — carefully.\n"
            'value = "not just a tool"\n'
            "```\n"
        )
        self.assertEqual(surface_scan.scan(text), [])

    def test_frontmatter_is_not_scanned(self) -> None:
        text = (
            "---\n"
            'title: "A Guide to the Vibrant Landscape"\n'
            "description: Great question — delve into it now.\n"
            "---\n\n"
            "The report is due Friday.\n"
        )
        self.assertEqual(surface_scan.scan(text), [])

    def test_inline_code_is_not_scanned(self) -> None:
        text = "Run `delve into the vibrant landscape` once, then stop.\n"
        self.assertEqual(surface_scan.scan(text), [])

    def test_url_is_not_scanned(self) -> None:
        text = "See https://example.com/a—b for the note.\n"
        self.assertEqual(surface_scan.scan(text), [])

    def test_prose_outside_code_is_still_scanned(self) -> None:
        text = (
            "```\n"
            "A dash — inside code.\n"
            "```\n\n"
            "A dash — in prose.\n"
        )
        findings = surface_scan.scan(text)
        dashes = [f for f in findings if f["pattern"] == "em_dash"]
        self.assertEqual(len(dashes), 1)
        self.assertEqual(dashes[0]["line"], 5)

    def test_invisible_mark_in_prose_is_still_reported(self) -> None:
        findings = surface_scan.scan("A zero\u200bwidth mark in prose.\n")
        patterns = {f["pattern"] for f in findings}
        self.assertIn("invisible_char", patterns)

    # Pattern 19, the catalog's own example: the colon sits inside the bold span.
    def test_bold_label_with_colon_inside_bold_is_reported(self) -> None:
        line = (
            "- **User Experience:** The user experience has been significantly "
            "improved with a new interface.\n"
        )
        patterns = {f["pattern"] for f in surface_scan.scan(line)}
        self.assertIn("bold_label", patterns)

    def test_bold_label_with_colon_after_bold_is_reported(self) -> None:
        line = "- **Performance**: Performance has been enhanced.\n"
        patterns = {f["pattern"] for f in surface_scan.scan(line)}
        self.assertIn("bold_label", patterns)

    def test_plain_bold_list_item_is_not_a_label(self) -> None:
        line = "- **Performance** was good this quarter.\n"
        patterns = {f["pattern"] for f in surface_scan.scan(line)}
        self.assertNotIn("bold_label", patterns)

    # m1: structural triggers are phrases, not substrings.
    def test_not_just_does_not_match_cannot_justify(self) -> None:
        patterns = {f["pattern"] for f in surface_scan.scan("We cannot justify the cost.\n")}
        self.assertNotIn("not_x_but_y", patterns)

    def test_not_just_does_not_match_not_justified(self) -> None:
        patterns = {f["pattern"] for f in surface_scan.scan("The delay was not justified.\n")}
        self.assertNotIn("not_x_but_y", patterns)

    def test_single_generic_verb_is_weak(self) -> None:
        findings = [
            f for f in surface_scan.scan("The API offers a token.\n") if f["pattern"] == "avoiding_is"
        ]
        self.assertTrue(findings, "offers must still be a candidate")
        self.assertTrue(all(f["severity"] == "weak" for f in findings))

    def test_two_generic_verbs_stay_strong(self) -> None:
        findings = [
            f
            for f in surface_scan.scan("The API offers two features.\n")
            if f["pattern"] == "avoiding_is"
        ]
        self.assertTrue(findings)
        self.assertTrue(all(f["severity"] == "strong" for f in findings))

    # Review 2: the coverage note must not claim per-pattern attribution.
    def test_coverage_note_does_not_claim_per_pattern_detection(self) -> None:
        catalog = (
            ROOT / "stages/03_surface/references/surface-patterns.md"
        ).read_text(encoding="utf-8")
        note = " ".join(catalog.split("## Scanner coverage", 1)[1].split())
        self.assertIn("does not attribute", note)
        self.assertNotIn("finds at least one trigger for patterns", note)


if __name__ == "__main__":
    unittest.main()
