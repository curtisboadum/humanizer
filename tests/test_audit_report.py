# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""The audit report must separate verifiable, best-effort, and not established."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))

import audit_report  # noqa: E402


ORIGINAL = "Acme raised $5 million in 2024. See https://example.com.\n"
FINAL = "Acme raised $6 million in 2024. See https://example.com.\n"


class TestAuditReport(unittest.TestCase):
    def test_report_has_three_tiers(self) -> None:
        report = audit_report.report(ORIGINAL, FINAL)
        self.assertIn("verifiable", report)
        self.assertIn("best_effort", report)
        self.assertIn("not_established", report)

    def test_report_flags_changed_fact(self) -> None:
        report = audit_report.report(ORIGINAL, FINAL)
        self.assertFalse(report["verifiable"]["facts"]["ok"])

    def test_report_text_makes_no_evasion_claim(self) -> None:
        report = audit_report.report(ORIGINAL, FINAL)
        text = report["text"].lower()
        for forbidden in ["undetectable", "human-written", "bypasses detectors", "removes all watermarks"]:
            self.assertNotIn(forbidden, text)

    def test_report_text_has_three_headings(self) -> None:
        report = audit_report.report(ORIGINAL, FINAL)
        self.assertIn("## Verifiable", report["text"])
        self.assertIn("## Best-effort", report["text"])
        self.assertIn("## Not established", report["text"])

    # M2: the report must not print a stronger claim than the tool proves.
    def test_report_does_not_print_bare_facts_ok(self) -> None:
        report = audit_report.report(ORIGINAL, ORIGINAL)
        self.assertNotIn("Facts: ok", report["text"])
        self.assertIn("no candidate changes found", report["text"])

    def test_report_names_fact_check_coverage(self) -> None:
        report = audit_report.report(ORIGINAL, ORIGINAL)
        text = report["text"].lower()
        for coverage in ["digit", "number word", "name", "quote", "url", "citation"]:
            self.assertIn(coverage, text)

    def test_report_flags_spelled_out_number_change(self) -> None:
        report = audit_report.report("It took two weeks.\n", "It took three weeks.\n")
        self.assertFalse(report["verifiable"]["facts"]["ok"])
        self.assertIn("candidate changes found", report["text"])


if __name__ == "__main__":
    unittest.main()
