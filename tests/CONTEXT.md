# tests - prove the deterministic layers

One job: prove the scripts, catalogs, and contracts behave as claimed.

## Inputs
- `_tools/*.py`
- `stages/*/references/*.md`
- `tests/test_*.py`

Each test builds its own fixtures in a temporary directory. No shared fixture
folder exists, and this contract must not name one.

Do NOT load: the whole skill at once.

## Process
1. Run `python3 -m unittest discover -s tests -v`.
2. If a test fails, fix the code or the catalog, not the assertion.
3. Re-run until green.

## Outputs
- The pass/fail summary printed by the test runner. No file is written.

## Check
All tests pass; the catalog tests assert 26 patterns, 10 narrative dimensions
plus STYLE, 30 core features, 5 AI model fingerprints, and 7 modes.
