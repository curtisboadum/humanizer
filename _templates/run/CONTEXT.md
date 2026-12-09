# run - one auditable writing pass

One job: hold the five stage sections and the final artifacts for one run.

## Inputs
- Working (this run): the user's draft and brief.
- Reference (every run): the skill's stage contracts and references.

Do NOT load: other runs.

## Process
1. Fill `run.md` in stage order.
2. Each section ends with a `check:` line: `pass` or `fail: <why>`.
3. Write `final.md` and `report.md` after 05 passes.

## Outputs
- `run.md`, `final.md`, `report.md`.

## Check
Every section has a `check:` line; 05 says `pass`; `report.md` uses the three
tiers and makes no evasion claim.
