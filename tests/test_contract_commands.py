# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Every command a stage contract names must actually run.

M1: `stages/05_verify/CONTEXT.md` told the model to run
`protected_spans.py <original> <final>`, which exits 2 on the missing
subcommand. A contract that names an unrunnable command is a defect, so the
test extracts the commands from the contracts and executes them.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COMMAND = re.compile(r"`(python3 _tools/[a-z_]+\.py[^`]*)`")

# Contract placeholders -> fixture filenames, so a contract can be read as a
# runnable recipe. Adding a new placeholder means adding it here; the test
# fails rather than skips when a command cannot be resolved.
PLACEHOLDERS = {
    "<original>": "original.md",
    "<final>": "final.md",
    "<rewrite>": "final.md",
    "<file>": "original.md",
    "<out>": "cleaned.md",
}


def _contracts() -> list[Path]:
    return sorted((ROOT / "stages").glob("*/CONTEXT.md"))


def _commands() -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for path in _contracts():
        text = path.read_text(encoding="utf-8")
        for match in COMMAND.finditer(text):
            found.append((path.relative_to(ROOT).as_posix(), match.group(1)))
    return found


class TestContractCommands(unittest.TestCase):
    def test_contracts_name_commands(self) -> None:
        self.assertGreaterEqual(
            len(_commands()),
            5,
            "no contract commands found; the extractor is broken, not the contracts",
        )

    def test_no_unresolved_placeholder(self) -> None:
        for contract, command in _commands():
            for token in command.split():
                if token.startswith("<") and token.endswith(">"):
                    self.assertIn(token, PLACEHOLDERS, f"{contract}: unknown placeholder {token}")

    def test_every_contract_command_runs(self) -> None:
        commands = _commands()
        # The floor lives here, not in a separate test: extraction and
        # execution cannot diverge if an empty extraction fails this test.
        self.assertGreaterEqual(
            len(commands),
            5,
            "no contract commands found; the extractor is broken, not the contracts",
        )
        fixtures = {
            "original.md": "The report is due Friday.\n",
            "final.md": "The report is due Friday.\n",
        }
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            for name, body in fixtures.items():
                (work / name).write_text(body, encoding="utf-8")

            for contract, command in commands:
                tokens = command.split()
                argv = [sys.executable]
                for token in tokens[1:]:
                    resolved = PLACEHOLDERS.get(token, token)
                    argv.append(str(work / resolved) if resolved in fixtures or resolved == "cleaned.md" else resolved)
                with self.subTest(contract=contract, command=command):
                    result = subprocess.run(
                        argv,
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotIn(
                        "usage:",
                        result.stderr,
                        f"{contract} names an unrunnable command: {command}\n{result.stderr}",
                    )
                    self.assertEqual(
                        result.returncode,
                        0,
                        f"{contract}: {command}\nstdout: {result.stdout}\nstderr: {result.stderr}",
                    )
                    # Exit status alone passes for `sys.exit(0)`. A command
                    # that prints nothing has not done the work it was named
                    # for, so the output has to carry something.
                    self.assertTrue(
                        result.stdout.strip(),
                        f"{contract}: {command} exited 0 and printed nothing",
                    )


if __name__ == "__main__":
    unittest.main()
