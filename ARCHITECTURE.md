# Architecture

This document explains why the repository is shaped the way it is. The short version: a model reading the whole skill at once would spend its context on material it does not need for the stage it is in. The layout is an attempt to make the right thing cheap.

## The context ladder

The repository follows Interpretable Context Methodology (ICM): a layered tree where each layer is read only when the layer above sends you there.

```
L0  SKILL.md                 entry point, one page, routes to a stage
L1  CONTEXT.md               pipeline map: inputs, process, outputs, check
L2  stages/NN_*/CONTEXT.md   one stage contract, four sections
L3  stages/NN_*/references/  the only material that stage needs
L4  <workspace>/.humanizer/  run artifacts, written outside the skill
```

Two rules hold the ladder together:

1. **One contract plus its references stays under 8,200 tokens.** `tests/test_walk.py` measures this. When the surface catalog grew, the budget failed at 8,286 tokens, and the fix was to trim the prose, not to raise the ceiling.
2. **Run artifacts never live inside the skill.** A run writes to the user's workspace. The skill folder is the factory, not the filing cabinet.

`AGENTS.md` exists because most agent harnesses look for that name first. It is a pointer to `SKILL.md`, not a second entry point, and a test asserts that `SKILL.md` stays a router rather than becoming a manual.

## Module map

Seven scripts, standard library only, no shared state:

| Module | Responsibility | Determinism |
|---|---|---|
| `protected_spans.py` | Find and mask code, URLs, frontmatter, quotations | exact |
| `layer_a.py` | Invisible Unicode hygiene, protected-span aware | exact |
| `surface_scan.py` | Report lexical and structural candidates | exact |
| `fact_diff.py` | Compare digits, number words, names, quotes, URLs, citations | exact |
| `audit_report.py` | Compose the three-tier report | exact |
| `hook_check.py` | Post-write entry point for editor hooks | exact |
| `links.py` | Resolve every relative link and input a contract names | exact |

The model never runs these as a black box. Each stage contract names the command it expects and what a passing result looks like, so a run is reproducible from the transcript.

## Where judgment lives

Determinism is easy to over-promise. This is the honest boundary:

- **The scanner** reports candidates. It does not decide. `surfaces_scan.py` will flag a single "offers" as a weak candidate in a technical document where "offers" is the correct verb. That is by design: the stage 03 contract decides, and records why a candidate stays.
- **The discourse audit** compares a text against published aggregate tendencies from fiction. For a technical reference page it is mostly noise, and `stages/04_discourse/references/nonfiction-map.md` says which dimensions to skip.
- **`fact_diff`** is a candidate finder. It catches a changed digit, a changed number word, a dropped name, a reworded quotation. It does not know whether a paraphrase preserved meaning.

Everything in that list is reported as best-effort or as a candidate. None of it is reported as proof.

## Data flow

```
draft ──► 01_brief ──► protected span list, mode, ownership
             │
             ▼
        02_hygiene ──► cleaned draft (spans untouched)
             │
             ▼
        03_surface ──► rewrite against 26 patterns
             │
             ▼
        04_discourse ──► 30 features, dispositions
             │
             ▼
        05_verify ──► fact diff + span diff + hygiene counts
             │
             ▼
        report: verifiable | best-effort | not established
```

The verification step runs the same functions the earlier stages ran, against the original and the final text. That is deliberate: a check that shares no code with the transformation is the only kind worth trusting.

## Failure modes this design addresses

**The rewrite silently changes a fact.** `fact_diff` compares digits, spelled-out number words, names, quotations, URLs, and citations. Number words were added after a review found "two weeks" becoming "three weeks" while the report said facts were fine.

**The rewrite edits code.** Fenced code, inline code, URLs, and frontmatter are masked before any transformation. Unclosed fences run to end of file.

**The gate cries wolf.** A verification step that flags ordinary prose edits trains its reader to ignore it. Standalone "one" is not counted as a quantity, and sentence-initial determiners are not read as people's names, because both were producing false positives in real use.

**The report overstates.** The report never prints a bare "facts ok". It prints the coverage of the check and the tier it belongs to.

## Testing strategy

Tests assert behaviour, not implementation. The ones worth reading:

- `test_protected_spans.py` and `test_layer_a.py` cover fence variants, CRLF, BOM, binary refusal, and unclosed fences.
- `test_fact_diff.py` includes negative cases: a synonym rewrite is not a fact change, a benign article substitution is not a fact change.
- `test_contract_commands.py` extracts every command a stage contract names and executes it, so a contract cannot rot into an unrunnable instruction.
- `test_walk.py` measures the context budget and the routing.
- `test_repo_hygiene.py` proves the repository ships no invisible characters, no absolute home paths, and no forbidden claims.

## Deliberate omissions

- No third-party dependencies. The toolkit runs on a clean Python install, which matters when it is wired into an editor hook that must never fail.
- No network calls, in the tools or the tests.
- No classifier and no detector. The project does not attempt to score text for AI authorship, and says so.
