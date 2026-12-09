# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""A hardcoded test count rots the first time a test is added.

The README advertises how many tests the project runs, and that number is the
first thing a reader can check. This keeps it equal to the real count instead
of trusting whoever last edited the line.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
CLAIM = re.compile(r"(\d+)\s+tests\b")


def discovered_test_count() -> int:
    """Count every test the project runs, including this one."""
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT / "tests"))
    return suite.countTestCases()


class TestReadmeCounts(unittest.TestCase):
    def test_every_advertised_test_count_is_real(self) -> None:
        text = README.read_text(encoding="utf-8")
        claimed = [int(match.group(1)) for match in CLAIM.finditer(text)]
        self.assertTrue(claimed, "README no longer advertises a test count")
        actual = discovered_test_count()
        for number in claimed:
            self.assertEqual(
                number,
                actual,
                f"README says {number} tests; the suite runs {actual}",
            )


if __name__ == "__main__":
    unittest.main()
