# _shared - the factory

One job: hold the rules that do not change per run.

## Inputs
- `voice.md` - neutral natural voice; sample handling.
- `lexicon.json` - stock words and structural triggers.
- `provenance.md` - ownership, disclosures, honest limits.
- `vendor.md` - upstream repos, commits, licenses, adaptations.

Do NOT load: the whole folder for every stage. Load only the file the stage's
contract names.

## Process
1. The stage contract names the file.
2. Read that file only.
3. If a rule changes, edit it here, not in a stage.

## Outputs
- Stable reference. No run writes here.

## Check
`python3 _tools/links.py` confirms every path resolves; no stage copies a
factory rule into its own references.
