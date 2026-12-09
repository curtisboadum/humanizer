# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Vendored files are reproduced byte-for-byte, and a hash proves it.

The repository reproduces third-party code under its own license. A silent
edit to a vendored file would break provenance and, in the case of the Unicode
library, could quietly change how text is cleaned. These hashes are the
guarantee; the repository-hygiene scan excludes this directory because the
Unicode library legitimately contains zero-width characters as data.

To update a pin: change the upstream revision in NOTICE and in
_shared/vendor.md, re-copy the file, and update the hash here in the same
commit.
"""

from __future__ import annotations

import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PINS = {
    "_tools/vendor/watermarks_remover/common.py": (
        "e3477b6b2184145c0778c31d8dbd582629ef5d1400e8f9935b5ba7e65f56f5f2"
    ),
    "_tools/vendor/watermarks_remover/text_unicode.py": (
        "ed86ed9715f40e306371731f97bf6f2a63f6a7719674630afac89eb3741bc6fd"
    ),
    "_tools/vendor/watermarks_remover/LICENSE": (
        "7b238ac3774945dae85fad6e83819b43f7d5f48c181ecb4d005e5e91fe7e0ec1"
    ),
    "_tools/vendor/humanizer_upstream/LICENSE": (
        "4ac4810254ab36d45419141aeb8e69bf50652cfafe5b2dab947d06d44e5cbf96"
    ),
    "_tools/vendor/humanizer_upstream/NOTICE.md": (
        "9d3e085c9d0f51521def94070966b702ac48ab1540d22bcd09c5f0f00c167435"
    ),
}


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TestVendorPins(unittest.TestCase):
    def test_every_pinned_file_matches_its_hash(self) -> None:
        mismatched = []
        for relative, expected in sorted(PINS.items()):
            path = ROOT / relative
            self.assertTrue(path.is_file(), f"missing vendored file: {relative}")
            actual = _digest(path)
            if actual != expected:
                mismatched.append(f"{relative}\n  expected {expected}\n  actual   {actual}")
        self.assertEqual(mismatched, [], "\n".join(mismatched))

    def test_no_unpinned_file_entered_the_vendor_tree(self) -> None:
        """No third-party source arrives without a hash.

        Bytecode is skipped: ``__pycache__`` is written by the interpreter the
        moment a vendored module is imported, so counting it would make this
        test depend on whether the suite had run before.
        """
        present = {
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / "_tools" / "vendor").rglob("*")
            if path.is_file() and path.suffix != ".pyc" and "__pycache__" not in path.parts
        }
        self.assertEqual(sorted(present - set(PINS)), [])

    def test_vendor_tree_holds_only_what_is_imported(self) -> None:
        """Dead third-party code is a liability, not a provenance badge.

        Layer A imports ``text_unicode`` and ``common``. Anything else in this
        directory is code the project neither runs nor vouches for, and an
        unused stylometry detector in a repository that promises not to score
        authorship reads as exactly the thing it denies.
        """
        present = sorted(
            path.name
            for path in (ROOT / "_tools" / "vendor" / "watermarks_remover").iterdir()
            if path.is_file()
        )
        self.assertEqual(present, ["LICENSE", "common.py", "text_unicode.py"])


if __name__ == "__main__":
    unittest.main()
