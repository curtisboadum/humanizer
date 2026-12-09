# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""The cold walk: every stage routes, and one contract plus its inputs is small."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGES = [
    "stages/01_brief",
    "stages/02_hygiene",
    "stages/03_surface",
    "stages/04_discourse",
    "stages/05_verify",
]

# The walk test asks for "about 8,000 tokens". Four characters per token is a
# conservative English estimate; the headroom keeps the check from failing on
# a harmless paragraph edit while still catching a shelf that has outgrown a
# single read.
TOKEN_BUDGET = 8200


def _estimate_tokens(text: str) -> float:
    return len(text) / 4


class TestWalk(unittest.TestCase):
    def test_root_routes_to_every_stage(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for stage in STAGES:
            self.assertIn(stage, skill, f"SKILL.md does not route to {stage}")

    def test_every_stage_contract_names_an_input(self) -> None:
        for stage in STAGES:
            text = (ROOT / stage / "CONTEXT.md").read_text(encoding="utf-8")
            inputs = text.split("## Inputs", 1)[1].split("## Process", 1)[0]
            self.assertIn("Reference", inputs, f"{stage} names no reference input")

    def test_one_contract_plus_inputs_stays_under_budget(self) -> None:
        for stage in STAGES:
            contract = (ROOT / stage / "CONTEXT.md").read_text(encoding="utf-8")
            texts = [contract]
            for path in sorted((ROOT / stage / "references").glob("*.md")):
                texts.append(path.read_text(encoding="utf-8"))
            for name in re.findall(r"_shared/([A-Za-z0-9_.-]+\.\w+)", contract):
                shared = ROOT / "_shared" / name
                if shared.is_file():
                    texts.append(shared.read_text(encoding="utf-8"))
            estimate = _estimate_tokens("\n".join(texts))
            self.assertLess(
                estimate,
                TOKEN_BUDGET,
                f"{stage} needs about {estimate:.0f} tokens; split the shelf",
            )

    def test_run_template_has_five_checks(self) -> None:
        text = (ROOT / "_templates" / "run" / "run.md").read_text(encoding="utf-8")
        self.assertEqual(text.count("- check:"), 5)

    def test_no_fact_lives_in_two_contracts(self) -> None:
        # The stage contracts must route, not duplicate the catalogs. The
        # catalog headings belong to stage 03; the feature rows to stage 04.
        for stage in STAGES:
            text = (ROOT / stage / "CONTEXT.md").read_text(encoding="utf-8")
            self.assertNotIn("### 1. Not X but Y", text, f"{stage} copies the surface catalog")
            self.assertNotRegex(text, r"(?m)^\|\s*[A-Z]{2,5}-\d{2}\s*\|", f"{stage} copies the taxonomy")


if __name__ == "__main__":
    unittest.main()
