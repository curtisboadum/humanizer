# 04_discourse - audit the narrative defaults

One job: audit the draft against the 30 core discourse features and propose
targeted revisions, not a template.

## Inputs
- Working (this run): the surface rewrite and the brief.
- Reference (every run): `references/discourse-taxonomy.md`
- Reference (every run): `references/nonfiction-map.md`
- Reference (every run): `references/fingerprints.md`

Do NOT load: the surface catalog or the hygiene tools.

## Process
1. Load only the dimensions the mode matrix marks `high` or `medium`.
2. For each applicable feature, answer its question from the text and record
   the observed value.
3. Compare to the AI/human tendency only as a diagnostic. A match is not a
   verdict.
4. Flag: (a) AI-elevated defaults doing no work, (b) human-elevated absences
   that weaken the piece, (c) fingerprint matches.
5. For each flag, choose: keep (intentional), revise (specific edit), or not
   applicable. Never invent ambiguity, nonlinearity, named references, or
   quirks to hit a feature.

## Outputs
- Chat mode: the audit table and revision notes, returned to 05.
- Audit mode: the `discourse` section of `run.md`.

## Check
Every flagged feature has a disposition; no fiction-only feature is applied to
non-fiction; no fabricated specifics; observations are separated from
inferences.
