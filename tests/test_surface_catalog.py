# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""The surface catalog must contain all 26 patterns with examples."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "stages" / "03_surface" / "references" / "surface-patterns.md"

PATTERN = re.compile(r"^### (\d{1,2})\.\s+(.+)$", re.M)


class TestSurfaceCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = CATALOG.read_text(encoding="utf-8")
        cls.matches = PATTERN.findall(cls.text)

    def test_has_26_patterns(self) -> None:
        self.assertEqual(len(self.matches), 26, f"found {len(self.matches)} pattern headings")

    def test_numbering_is_complete(self) -> None:
        numbers = sorted(int(n) for n, _ in self.matches)
        self.assertEqual(numbers, list(range(1, 27)))

    def test_each_pattern_has_problem_and_examples(self) -> None:
        sections = re.split(r"(?m)^### \d{1,2}\.\s+", self.text)[1:]
        self.assertEqual(len(sections), 26)
        for index, section in enumerate(sections, start=1):
            self.assertIn("**Problem:**", section, f"pattern {index} missing Problem")
            self.assertIn("**Before", section, f"pattern {index} missing Before")
            self.assertIn("**After", section, f"pattern {index} missing After")

    def test_source_is_attributed(self) -> None:
        self.assertIn("Wikipedia", self.text)
        self.assertIn("blader/humanizer", self.text)
        self.assertIn("MIT", self.text)

    def test_voice_override_is_documented(self) -> None:
        self.assertIn("sample", self.text.lower())
        self.assertIn("dash", self.text.lower())


if __name__ == "__main__":
    unittest.main()
