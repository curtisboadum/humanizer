# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""End-to-end: the audit_report CLI on real files, including a dirty mark."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "_tools" / "audit_report.py"

ORIGINAL = (
    "Great question! Acme raised $5 million in 2024.\n\n"
    "A zero\u200bwidth mark and a dash \u2014 here.\n\n"
    "See https://example.com/data.\n"
)
FINAL = (
    "Acme raised $5 million in 2024.\n\n"
    "A zero-width mark and a dash, here.\n\n"
    "See https://example.com/data.\n"
)


class TestPipeline(unittest.TestCase):
    def _run(self, original: str, final: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            before = Path(tmp) / "original.md"
            after = Path(tmp) / "final.md"
            before.write_text(original, encoding="utf-8")
            after.write_text(final, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(TOOL), str(before), str(after)],
                capture_output=True,
                text=True,
            )

    def test_clean_rewrite_passes(self) -> None:
        result = self._run(ORIGINAL, FINAL)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("## Verifiable", result.stdout)
        self.assertIn("Invisible marks outside protected spans: 1 -> 0", result.stdout)
        self.assertIn("Protected spans: ok", result.stdout)

    def test_changed_fact_fails(self) -> None:
        result = self._run(ORIGINAL, FINAL.replace("$5 million", "$6 million"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("candidate changes found", result.stdout)

    def test_json_has_the_three_tiers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            before = Path(tmp) / "original.md"
            after = Path(tmp) / "final.md"
            before.write_text(ORIGINAL, encoding="utf-8")
            after.write_text(FINAL, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(TOOL), str(before), str(after), "--json"],
                capture_output=True,
                text=True,
            )
            data = json.loads(result.stdout)
            self.assertEqual(set(data), {"verifiable", "best_effort", "not_established", "text"})


if __name__ == "__main__":
    unittest.main()
