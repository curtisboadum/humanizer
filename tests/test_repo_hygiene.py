# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Repository hygiene: no hidden marks, no personal paths, no false claims.

This is the project applying its own rules to itself. A writing tool that ships
invisible characters, a developer's home directory in its source, or a claim it
forbids in its output would be its own best counter-example.
"""

from __future__ import annotations

import re
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TEXT_SUFFIXES = {".md", ".py", ".json", ".sh", ".yml", ".yaml", ".txt", ".toml"}
# Vendored upstream files are reproduced byte-for-byte under their own license,
# and one of them is a Unicode library that necessarily contains zero-width
# characters as data. They are pinned by SHA-256 in test_vendor_pins.py, which
# is a stronger guarantee than scanning their contents.
VENDOR = "_tools/vendor"

FORBIDDEN = (
    "undetectable",
    "human-written",
    "bypasses detectors",
    "removes all watermarks",
)
NEGATION = re.compile(r"never|not |do not|no evidence|cannot|forbidden|must not")


def _text_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if VENDOR in path.as_posix():
            continue
        if path.suffix not in TEXT_SUFFIXES:
            continue
        files.append(path)
    return sorted(files)


class TestTheScanHasSomethingToScan(unittest.TestCase):
    """Every check below is vacuous if the walk finds no files.

    The five scans in this module all assert that a list of offenders is
    empty. A walker that returned nothing, through a wrong suffix set or an
    over-broad skip, would turn all of them green while reading no file.
    """

    def test_the_file_list_is_not_empty(self) -> None:
        files = _text_files()
        self.assertGreater(
            len(files), 20, f"only {len(files)} files found; the walker is broken"
        )

    def test_the_file_list_contains_the_files_that_matter(self) -> None:
        names = {path.relative_to(ROOT).as_posix() for path in _text_files()}
        for required in (
            "README.md",
            "SKILL.md",
            "tests/test_repo_hygiene.py",
            "_tools/layer_a.py",
        ):
            self.assertIn(required, names)

    def test_the_vendor_exclusion_covers_the_pinned_tree_only(self) -> None:
        names = {path.relative_to(ROOT).as_posix() for path in _text_files()}
        self.assertFalse([name for name in names if name.startswith(VENDOR + "/")])


class TestNoHiddenCharacters(unittest.TestCase):
    def test_no_format_or_private_use_characters(self) -> None:
        offenders = []
        for path in _text_files():
            text = path.read_text(encoding="utf-8", errors="replace")
            for index, char in enumerate(text):
                if unicodedata.category(char) in {"Cf", "Co", "Cs"}:
                    offenders.append(
                        f"{path.relative_to(ROOT)}: U+{ord(char):04X} at offset {index}"
                    )
                    break
        self.assertEqual(offenders, [], "\n".join(offenders))

    def test_no_zero_width_lookalikes(self) -> None:
        offenders = []
        for path in _text_files():
            text = path.read_text(encoding="utf-8", errors="replace")
            if re.search(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]", text):
                offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [], "\n".join(offenders))


class TestNoPersonalPaths(unittest.TestCase):
    def test_no_absolute_home_directories(self) -> None:
        pattern = re.compile(r"/(Users|home)/[A-Za-z0-9._-]+")
        offenders = []
        for path in _text_files():
            for number, line in enumerate(
                path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
            ):
                if pattern.search(line):
                    offenders.append(f"{path.relative_to(ROOT)}:{number}")
        self.assertEqual(offenders, [], "\n".join(offenders))

    def test_no_credential_shapes(self) -> None:
        pattern = re.compile(r"(ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})")
        offenders = []
        for path in _text_files():
            if path.suffix == ".md" and path.name in {"README.md", "NOTICE"}:
                continue
            for number, line in enumerate(
                path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
            ):
                if pattern.search(line):
                    offenders.append(f"{path.relative_to(ROOT)}:{number}")
        self.assertEqual(offenders, [], "\n".join(offenders))


class TestClaimsAreNegated(unittest.TestCase):
    """A forbidden phrase may appear only where the text forbids it."""

    def test_forbidden_phrase_is_negated_in_context(self) -> None:
        offenders = []
        for path in _text_files():
            if VENDOR in path.as_posix() or path.suffix != ".md":
                continue
            section = ""
            previous = ""
            for number, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1
            ):
                if line.startswith("## "):
                    section = line.lower()
                low = line.lower()
                # A phrase is honest if the sentence, the line above it, or the
                # section heading marks it as something the project forbids.
                window = previous + " " + low
                negated = NEGATION.search(window) or NEGATION.search(section)
                for phrase in FORBIDDEN:
                    if phrase in low and not negated:
                        offenders.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
                previous = low
        self.assertEqual(offenders, [], "\n".join(offenders))


class TestProjectIdentity(unittest.TestCase):
    def test_readme_declares_license_and_scope(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("## What it does not do", readme)
        self.assertIn("MIT", readme)

    def test_license_is_mit(self) -> None:
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)

    def test_notice_names_both_upstream_repositories(self) -> None:
        notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
        self.assertIn("blader/humanizer", notice)
        self.assertIn("guillaumemeyer/watermarks-remover", notice)
        self.assertIn("a32f24407364c74c812b43c15926d638bee1e072", notice)
        self.assertIn("2db303663cc9dcc6c502e946db2fa500df285dd3", notice)


if __name__ == "__main__":
    unittest.main()
