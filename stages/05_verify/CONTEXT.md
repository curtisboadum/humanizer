# 05_verify - prove what changed

One job: prove what changed, what did not, and what cannot be proven.

## Inputs
- Working (this run): the original, the final text, the brief, and the audit.
- Reference (every run): `references/verification.md`
- Reference (every run): `references/responsible-use.md`

Do NOT load: the full taxonomy or the surface catalog.

## Process
1. Run `python3 _tools/fact_diff.py <original> <final>`.
2. Run `python3 _tools/protected_spans.py check <original> <final>`.
3. Run `python3 _tools/surface_scan.py <final> --json`.
4. Optionally run `python3 _tools/audit_report.py <original> <final> --json`.
5. Write the report in three tiers: verifiable, best-effort, not established.

## Outputs
- Chat mode: the final text plus the report.
- Audit mode: `final.md` and `report.md` in the run folder.

## Check
No facts lost; protected spans byte-identical; the report claims no detector
evasion or human authorship; residual tells are listed with reasons.
