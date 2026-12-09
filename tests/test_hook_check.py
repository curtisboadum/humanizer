# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Hook check: reports only, never rewrites, always exits zero."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "_tools" / "hook_check.py"


class TestHookCheck(unittest.TestCase):
    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(HOOK), *args],
            capture_output=True,
            text=True,
        )

    def test_dirty_file_reports_without_modifying(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "draft.md"
            content = (
                "Great question! It's not just a tool, it's a statement.\n\n"
                "A dash \u2014 here.\n"
            )
            path.write_text(content, encoding="utf-8")
            before = path.read_bytes()
            result = self._run(str(path))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("humanizer check", result.stdout)
            self.assertIn("surface candidates", result.stdout)
            self.assertEqual(path.read_bytes(), before, "hook must never rewrite the file")

    def test_clean_file_is_silent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "clean.md"
            path.write_text("The report is due Friday. The team met on Tuesday.\n", encoding="utf-8")
            result = self._run(str(path))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), "")

    # Silence on its own would be satisfied by a hook that returns immediately,
    # so the JSON view has to prove the file was actually examined.
    def test_silence_means_checked_and_clean(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "clean.md"
            path.write_text("The report is due Friday.\n", encoding="utf-8")
            result = self._run(str(path), "--json")
            data = json.loads(result.stdout)
            self.assertIs(data["checked"], True)
            self.assertEqual(data["path"], str(path))
            self.assertEqual(data["surface"], [])

    def test_code_fence_is_checked_not_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text("```\nGreat question!\n```\n", encoding="utf-8")
            data = json.loads(self._run(str(path), "--json").stdout)
            self.assertIs(data["checked"], True)
            self.assertEqual(data["surface"], [])

    def test_code_fence_is_silent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text(
                "# Notes\n\n```python\n# Great question! Let's delve in \u2014 carefully.\n"
                'value = "not just a tool"\n```\n',
                encoding="utf-8",
            )
            result = self._run(str(path))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), "")

    def test_binary_file_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "binary.bin"
            path.write_bytes(b"\x00\x01\xff")
            result = self._run(str(path))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), "")

    def test_binary_reports_that_it_was_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "binary.bin"
            path.write_bytes(b"\x00\x01\xff")
            data = json.loads(self._run(str(path), "--json").stdout)
            self.assertIs(data["checked"], False)
            self.assertEqual(data["reason"], "UnicodeDecodeError")

    def test_missing_file_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run(str(Path(tmp) / "absent.md"))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), "")

    def test_missing_file_reports_that_it_was_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            absent = Path(tmp) / "absent.md"
            data = json.loads(self._run(str(absent), "--json").stdout)
            self.assertIs(data["checked"], False)
            self.assertEqual(data["reason"], "missing")

    # A prose file the hook cannot decode must not read as "clean".
    def test_unreadable_prose_is_reported_not_silent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "draft.md"
            path.write_bytes(b"The caf\xe9 is open.\n")
            result = self._run(str(path))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("skipped", result.stdout.lower())

    def test_json_reports_both_layers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "draft.md"
            path.write_text("A dash \u2014 here, and a zero\u200bwidth mark.\n", encoding="utf-8")
            result = self._run(str(path), "--json")
            self.assertEqual(result.returncode, 0)
            data = json.loads(result.stdout)
            self.assertIn("hygiene", data)
            self.assertIn("surface", data)
            self.assertGreaterEqual(data["hygiene"]["suspicious_total"], 1)
            self.assertTrue(data["surface"])

    # The default contract is non-blocking: an editor hook must never fail a
    # tool call. CI needs the opposite, so the same code has a strict mode.
    def test_strict_fails_when_prose_cannot_be_decoded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "draft.md"
            path.write_bytes(b"The caf\xe9 is open.\n")
            result = self._run("--strict", str(path))
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("skipped", result.stdout.lower())

    def test_strict_fails_on_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run("--strict", str(Path(tmp) / "absent.md"))
            self.assertEqual(result.returncode, 1)

    def test_strict_fails_on_binary_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "image.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00")
            result = self._run("--strict", str(path))
            self.assertEqual(result.returncode, 1)

    def test_strict_passes_a_file_it_could_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "clean.md"
            path.write_text("The report is due Friday.\n", encoding="utf-8")
            result = self._run("--strict", str(path))
            self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
