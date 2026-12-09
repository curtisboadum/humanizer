# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Provenance metadata has to agree with itself and with the pinned revision.

Two files record the same upstream commits: ``NOTICE`` is the legal record,
``_shared/vendor.md`` is the working note. A reader who cross-checks them
should not find two different years for one commit, and a pinned hash should
be traceable to a named revision rather than a version number alone.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Dates confirmed against the GitHub API for the pinned commits.
DATES = {
    "blader/humanizer": "2026-11-19",
    "guillaumemeyer/watermarks-remover": "2026-12-08",
}

REVISIONS = {
    "blader/humanizer": "a32f24407364c74c812b43c15926d638bee1e072",
    "guillaumemeyer/watermarks-remover": "2db303663cc9dcc6c502e946db2fa500df285dd3",
}


class TestNotice(unittest.TestCase):
    def test_notice_and_vendor_note_give_the_same_date(self) -> None:
        sources = {
            "NOTICE": (ROOT / "NOTICE").read_text(encoding="utf-8"),
            "vendor.md": (ROOT / "_shared" / "vendor.md").read_text(encoding="utf-8"),
        }
        for repo, expected in DATES.items():
            for name, text in sources.items():
                parts = text.split(repo, 1)
                self.assertEqual(len(parts), 2, f"{name} does not mention {repo}")
                found = re.search(r"\((\d{4}-\d{2}-\d{2})\)", parts[1][:600])
                self.assertIsNotNone(found, f"{name} has no date for {repo}")
                self.assertEqual(
                    found.group(1),
                    expected,
                    f"{name} gives the wrong date for {repo}",
                )

    def test_notice_names_every_pinned_revision(self) -> None:
        notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
        for repo, revision in REVISIONS.items():
            self.assertIn(revision, notice, f"NOTICE lost the revision for {repo}")

    def test_lexicon_records_the_pinned_revision(self) -> None:
        data = json.loads(
            (ROOT / "_shared" / "lexicon.json").read_text(encoding="utf-8")
        )
        self.assertIn(
            "upstream_revision",
            data,
            "lexicon.json should name the commit it was adapted from",
        )
        self.assertRegex(data["upstream_revision"], r"^[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
