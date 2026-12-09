# humanizer - the five-stage writing pass

One job: take a draft and return a verified rewrite without losing facts,
voice, or protected spans.

## Inputs
- Working (this run): the user's request and draft.
- Reference (every run): `_shared/voice.md`
- Reference (every run): `_shared/provenance.md`
- Reference (per stage): the reference files named in that stage's contract.

Do NOT load: the whole `stages/` tree, prior runs, or every reference at once.

## Process
1. `stages/01_brief/CONTEXT.md` - decide mode, ownership, protected spans.
2. `stages/02_hygiene/CONTEXT.md` - strip invisible marks.
3. `stages/03_surface/CONTEXT.md` - rewrite the 26 surface patterns.
4. `stages/04_discourse/CONTEXT.md` - audit the 30 discourse features.
5. `stages/05_verify/CONTEXT.md` - prove what changed.

## Outputs
- Chat mode: the final text plus a short report.
- Audit mode: `.humanizer/<timestamp>/run.md`, `final.md`, `report.md`.
- Check mode: the report only.

## Check
The run is done when `05_verify` passes: facts intact, protected spans
byte-identical, no detector-evasion claim, and every audit flag has a
disposition.

## Run modes
- `chat` (default): stages run in-context; no files.
- `audit`: copy `_templates/run/` to `.humanizer/<timestamp>/`; each stage
  writes its section to `run.md` with a `check:` line.
- `check`: run `_tools/hook_check.py`; report only, never rewrite.

## ICM note
The harness reads `SKILL.md` as the entry file, not `AGENTS.md`; `AGENTS.md`
is a one-line pointer. The skill folder is the factory; run artifacts live in
the user's workspace, never here. This is the one deliberate naming deviation
from the ICM default, and it is recorded here so the walk test does not flag
it.
