# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""The discourse taxonomy must contain the published 10 dimensions and 30 features."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAXONOMY = ROOT / "stages" / "04_discourse" / "references" / "discourse-taxonomy.md"
FINGERPRINTS = ROOT / "stages" / "04_discourse" / "references" / "fingerprints.md"

DIMENSIONS = ["AGENT", "SOC", "EVT", "PLT", "STR", "SET", "TMP", "REV", "PER", "SIT"]
FEATURE_ROW = re.compile(r"^\|\s*([A-Z]{2,5}-\d{2})\s*\|", re.M)


class TestDiscourseTaxonomy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = TAXONOMY.read_text(encoding="utf-8")
        cls.rows = [
            line for line in cls.text.splitlines() if FEATURE_ROW.match(line)
        ]

    def test_has_ten_dimension_sections(self) -> None:
        for dim in DIMENSIONS:
            self.assertRegex(
                self.text,
                rf"(?m)^##\s+{dim}\b",
                f"missing dimension section {dim}",
            )

    def test_has_30_feature_rows(self) -> None:
        self.assertEqual(len(self.rows), 30, f"found {len(self.rows)} feature rows")

    def test_feature_ids_are_unique(self) -> None:
        ids = [FEATURE_ROW.match(row).group(1) for row in self.rows]
        self.assertEqual(len(ids), len(set(ids)))

    def test_each_row_has_question_and_options(self) -> None:
        for row in self.rows:
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            self.assertGreaterEqual(len(cells), 8, f"row too short: {row}")
            question = cells[3]
            options = cells[4]
            self.assertTrue(question.endswith("?"), f"question missing: {row}")
            self.assertTrue(options, f"options missing: {row}")

    def test_has_ai_and_human_tendencies(self) -> None:
        for row in self.rows:
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            self.assertTrue(cells[5], f"AI tendency missing: {row}")
            self.assertTrue(cells[6], f"human tendency missing: {row}")

    def test_fingerprints_cover_five_ai_models(self) -> None:
        text = FINGERPRINTS.read_text(encoding="utf-8")
        for model in ["Claude", "GPT", "Gemini", "DeepSeek", "Kimi"]:
            self.assertIn(model, text)

    def test_paper_limit_is_stated(self) -> None:
        self.assertIn("30 core", self.text)
        self.assertIn("304", self.text)
        self.assertIn("not a verdict", self.text.lower())

    def test_style_is_excluded_from_the_audit(self) -> None:
        self.assertRegex(
            self.text,
            r"(?is)STYLE.*excluded.*stage 03",
            "the STYLE section must say it is excluded and handled in stage 03",
        )


if __name__ == "__main__":
    unittest.main()
