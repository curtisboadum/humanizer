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
    "_tools/vendor/watermarks_remover/clean_text.py": (
        "e0142001913d2cdb3e3cd1abe447611e71da4f7ceff641c1f43282947bd54767"
    ),
    "_tools/vendor/watermarks_remover/common.py": (
        "e3477b6b2184145c0778c31d8dbd582629ef5d1400e8f9935b5ba7e65f56f5f2"
    ),
    "_tools/vendor/watermarks_remover/inspect_text.py": (
        "2459fafa7b142634f98f72c126ed7ec24f42547ba7891c7439b902b7871c63aa"
    ),
    "_tools/vendor/watermarks_remover/score_stylometry.py": (
        "a2f7ca522dfe9d145496814355c3103bde554f62c0042a40e070d07b76b151db"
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
        present = {
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / "_tools" / "vendor").rglob("*")
            if path.is_file()
        }
        self.assertEqual(sorted(present - set(PINS)), [])


if __name__ == "__main__":
    unittest.main()
