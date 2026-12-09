# 02_hygiene - strip invisible marks

One job: remove invisible Unicode and normalize exotic spaces without touching
protected spans.

## Inputs
- Working (this run): the draft and the brief from `01_brief`.
- Reference (every run): `references/layer-a.md`

Do NOT load: the surface catalog or the discourse taxonomy.

## Process
1. Run `python3 _tools/layer_a.py inspect <file> --json` (or `--stdin`).
2. If the report is clean, skip to 03.
3. Run `python3 _tools/layer_a.py clean <file> -o <out>`; the wrapper masks
   protected spans, cleans only the rest, and reassembles.
4. Record what was removed: character names, counts, and any spans skipped.

## Outputs
- Chat mode: the cleaned text, returned to 03.
- Audit mode: the `hygiene` section of `run.md` plus the cleaned text.

## Check
A second inspect returns zero removable marks; protected spans are
byte-identical; no binary input was processed.
