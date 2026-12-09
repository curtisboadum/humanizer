# 03_surface - rewrite the surface patterns

One job: rewrite the 26 surface patterns while preserving claims, facts, and
voice.

## Inputs
- Working (this run): the cleaned text and the brief.
- Reference (every run): `references/surface-patterns.md`
- Reference (every run): `references/voice-matching.md`
- Reference (every run): `../../_shared/voice.md`

Do NOT load: the discourse taxonomy or the verification tools.

## Process
1. Run `python3 _tools/surface_scan.py <file> --json` to mark candidates.
2. Rewrite strongest-first: §1-§5 on one sighting. A weak pattern needs
   company; one generic verb is weak by design.
3. Keep every supported claim. Do not add facts. Where the text is generic,
   add a specific detail you know to be true, or ask.
4. Match the voice: neutral by default; if a sample exists, match its sentence
   length, punctuation, and dash rate.
5. Write the final surface text, not a patch of flagged phrases.

## Outputs
- Chat mode: the rewritten text, returned to 04.
- Audit mode: the `surface` section of `run.md` plus the change log.

## Check
`python3 _tools/fact_diff.py <original> <rewrite>` reports no dropped or
changed facts; the top five tells are resolved or explicitly kept with a
reason; no new stock phrases were introduced.
