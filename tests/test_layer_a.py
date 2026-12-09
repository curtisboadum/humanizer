# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Layer A: invisible Unicode hygiene with protected-span masking."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))

import layer_a  # noqa: E402


DIRTY = "Hello\u200b world\u200c with\u00a0exotic spaces."
CLEAN = "Hello world with exotic spaces."


class TestLayerA(unittest.TestCase):
    def test_inspect_reports_hidden_characters(self) -> None:
        report = layer_a.inspect(DIRTY)
        self.assertGreater(report["suspicious_total"], 0)
        kinds = {hit["kind"] for hit in report["hits"]}
        self.assertTrue(kinds & {"strip", "space"})

    def test_clean_removes_hidden_characters(self) -> None:
        cleaned, stats = layer_a.clean(DIRTY)
        self.assertNotIn("\u200b", cleaned)
        self.assertNotIn("\u200c", cleaned)
        self.assertNotIn("\u00a0", cleaned)
        self.assertGreater(stats["removed_count"] + stats["replaced_count"], 0)

    def test_clean_is_idempotent(self) -> None:
        cleaned, first = layer_a.clean(DIRTY)
        # Without this the test is satisfied by a clean() that does nothing at
        # all: the input equals the input, and the second pass reports zero.
        self.assertNotEqual(cleaned, DIRTY)
        self.assertGreater(first["removed_count"] + first["replaced_count"], 0)
        cleaned_again, stats = layer_a.clean(cleaned)
        self.assertEqual(cleaned, cleaned_again)
        self.assertEqual(stats["removed_count"], 0)
        self.assertEqual(stats["replaced_count"], 0)

    def test_protected_code_block_is_untouched(self) -> None:
        text = (
            "Outside\u200b text.\n\n"
            "```python\n"
            'value = "inside\u200bcode"\n'
            "```\n"
        )
        cleaned, stats = layer_a.clean_with_protected_spans(text)
        self.assertNotIn("Outside\u200b", cleaned)
        self.assertIn('value = "inside\u200bcode"', cleaned)
        self.assertGreater(stats["protected_skipped"], 0)

    def test_protected_inline_code_is_untouched(self) -> None:
        text = "Use `a\u200bb()` outside\u200b.\n"
        cleaned, _ = layer_a.clean_with_protected_spans(text)
        self.assertIn("`a\u200bb()`", cleaned)
        self.assertNotIn("outside\u200b", cleaned)

    def test_protected_url_is_untouched(self) -> None:
        text = "See https://example.com/a\u200bb and remove\u200b this.\n"
        cleaned, _ = layer_a.clean_with_protected_spans(text)
        self.assertIn("https://example.com/a\u200bb", cleaned)
        self.assertNotIn("remove\u200b", cleaned)

    def test_binary_input_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "binary.bin"
            path.write_bytes(b"\x00\x01\x02\xff")
            result = subprocess.run(
                [sys.executable, str(ROOT / "_tools" / "layer_a.py"), "inspect", str(path)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("binary", (result.stdout + result.stderr).lower())

    # n1: inspect without --json must print the human report, not JSON.
    def test_inspect_default_output_is_readable_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dirty.md"
            path.write_text(DIRTY, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "_tools" / "layer_a.py"), "inspect", str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Length:", result.stdout)
            self.assertIn("Suspicious:", result.stdout)
            self.assertNotIn('"suspicious_total"', result.stdout)


if __name__ == "__main__":
    unittest.main()
