# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""The mode matrix must cover seven modes and not leak fiction features."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "stages" / "01_brief" / "references" / "mode-matrix.md"

MODES = ["fiction", "essay", "technical", "academic", "business", "social-email", "mixed"]
DIMENSIONS = ["AGENT", "SOC", "EVT", "PLT", "STR", "SET", "TMP", "REV", "PER", "SIT"]


class TestModeMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = MATRIX.read_text(encoding="utf-8")

    def test_has_seven_mode_sections(self) -> None:
        for mode in MODES:
            self.assertRegex(
                self.text,
                rf"(?m)^##\s+{re.escape(mode)}\b",
                f"missing mode section {mode}",
            )

    def test_each_mode_covers_all_ten_dimensions(self) -> None:
        sections = re.split(r"(?m)^##\s+", self.text)[1:]
        for section in sections:
            title = section.splitlines()[0].strip()
            if title not in MODES:
                continue
            for dim in DIMENSIONS:
                self.assertRegex(
                    section,
                    rf"(?m)^\|\s*{dim}\s*\|",
                    f"{title} is missing {dim}",
                )

    def test_technical_setting_is_not_high(self) -> None:
        sections = re.split(r"(?m)^##\s+", self.text)[1:]
        technical = next(s for s in sections if s.startswith("technical"))
        match = re.search(r"(?m)^\|\s*SET\s*\|\s*(\w+)\s*\|", technical)
        self.assertIsNotNone(match, "technical SET row missing")
        self.assertIn(match.group(1).lower(), {"skip", "low"})

    def test_fiction_marks_setting_high(self) -> None:
        sections = re.split(r"(?m)^##\s+", self.text)[1:]
        fiction = next(s for s in sections if s.startswith("fiction"))
        match = re.search(r"(?m)^\|\s*SET\s*\|\s*(\w+)\s*\|", fiction)
        self.assertIsNotNone(match, "fiction SET row missing")
        self.assertEqual(match.group(1).lower(), "high")

    def test_style_is_skipped_in_every_mode(self) -> None:
        sections = re.split(r"(?m)^##\s+", self.text)[1:]
        for section in sections:
            title = section.splitlines()[0].strip()
            if title not in MODES:
                continue
            match = re.search(r"(?m)^\|\s*STYLE\s*\|\s*(\w+)\s*\|", section)
            self.assertIsNotNone(match, f"{title} STYLE row missing")
            self.assertEqual(match.group(1).lower(), "skip", f"{title} must skip STYLE")


if __name__ == "__main__":
    unittest.main()
