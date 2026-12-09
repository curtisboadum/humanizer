# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Contract tests: the ICM tree exists and every working folder states its job."""

from __future__ import annotations

import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "SKILL.md",
    "CONTEXT.md",
    "AGENTS.md",
    "stages/01_brief/CONTEXT.md",
    "stages/02_hygiene/CONTEXT.md",
    "stages/03_surface/CONTEXT.md",
    "stages/04_discourse/CONTEXT.md",
    "stages/05_verify/CONTEXT.md",
    "_shared/CONTEXT.md",
    "_templates/run/CONTEXT.md",
    "tests/CONTEXT.md",
]

CONTRACTS = [
    "stages/01_brief/CONTEXT.md",
    "stages/02_hygiene/CONTEXT.md",
    "stages/03_surface/CONTEXT.md",
    "stages/04_discourse/CONTEXT.md",
    "stages/05_verify/CONTEXT.md",
    "_shared/CONTEXT.md",
    "_templates/run/CONTEXT.md",
    "tests/CONTEXT.md",
]

SECTIONS = ["## Inputs", "## Process", "## Outputs", "## Check"]


class TestContracts(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        for rel in REQUIRED:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_each_contract_has_four_sections(self) -> None:
        for rel in CONTRACTS:
            text = (ROOT / rel).read_text(encoding="utf-8")
            for section in SECTIONS:
                self.assertIn(section, text, f"{rel} is missing {section}")

    def test_skill_frontmatter_names_humanizer(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---"), "SKILL.md needs YAML frontmatter")
        self.assertRegex(text, r"(?m)^name:\s*humanizer\s*$")
        self.assertIn("description:", text)

    def test_links_resolve(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "_tools" / "links.py"), str(ROOT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.returncode,
            0,
            f"links.py failed:\n{result.stdout}\n{result.stderr}",
        )

    def test_no_stage_output_folder_inside_skill(self) -> None:
        for stage in (ROOT / "stages").iterdir():
            if stage.is_dir():
                self.assertFalse(
                    (stage / "output").exists(),
                    f"{stage.name} must not hold run output; runs write to the user's workspace",
                )

    def test_skill_md_is_a_router_not_a_manual(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertLessEqual(
            len(text.splitlines()),
            100,
            "SKILL.md should route; move detail into stage contracts",
        )
        self.assertNotIn("### 1. Not X but Y", text, "surface catalog belongs in stage 03")


if __name__ == "__main__":
    unittest.main()
