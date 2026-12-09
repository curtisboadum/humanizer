# humanizer

A five-stage writing pass that removes AI tells from prose without losing facts or protected spans. Voice is matched by judgment, and the report says so.

It ships as a deterministic Python toolkit plus a set of agent contracts. Run it from a shell, wire it into a hook, or hand the contracts to a model and let it follow the pipeline.

[![ci](https://github.com/curtisboadum/humanizer/actions/workflows/ci.yml/badge.svg)](https://github.com/curtisboadum/humanizer/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)

## The problem

Ask ten models to write the same paragraph and you get the same moves: the same cadence, the same closing line that explains why the passage mattered, the same confidence with nothing behind it. Editors call it slop.

A find-and-replace list fails at this in two directions. It rewrites text you needed (names, code, quotations), and it cannot see structure at all: the paragraph that resolves too neatly, the essay that states its own moral.

This project treats a rewrite as a pipeline with gates, not a regex.

## The five stages

The order is a contract: each stage's check has to pass before the next is worth running. The tool-backed checks are mechanical. The rest are judgment, and the report marks them best-effort.

| Stage | Job | What proves it |
|---|---|---|
| `01_brief` | Fix the mode, the ownership, and the spans that must not change | span list resolves |
| `02_hygiene` | Strip invisible Unicode and space homoglyphs | before and after counts |
| `03_surface` | Rewrite the 26 surface patterns | candidate scanner (21 of 26 have a family; 5 are judgment only) |
| `04_discourse` | Audit 30 discourse features | taxonomy checks |
| `05_verify` | Prove what changed and what cannot be proven | fact diff and span diff |

## Design decisions

**Deterministic first.** Three stages ship a gate that is pure Python with no model in the loop: hygiene, the surface scan, and verification. The other two, brief and discourse, are judgment, and their sections in the report are labelled that way. A model decides what to rewrite; it does not decide whether the rewrite is acceptable.

**Protected spans are byte-identical.** Fenced code, inline code, URLs, frontmatter, and quoted speech are masked before any transformation and compared afterwards. If a rewrite changes a span, the check fails. Getting this right took two rounds of fence hardening: tildes, indented fences, longer closing markers, and unclosed fences that run to end of file.

**The report has three tiers.** Verifiable (counts and diffs), best-effort (judgment), and not established (authorship, detector evasion, vendor watermark removal). A report that lists only successes is incomplete.

**Honesty is a constraint, not a disclaimer.** The skill is forbidden from claiming that text is undetectable, that it will pass a detector, that a statistical watermark is gone, or that a human wrote it. Those phrases appear in the source only under headings that forbid them. A test checks for those four, which is a guardrail against known claims, not a proof of honesty.

## Quickstart

No dependencies. Python 3.9 or newer.

```bash
git clone https://github.com/curtisboadum/humanizer
cd humanizer
make test      # 145 tests
make demo      # walk the pipeline on a bundled sample
make check     # every gate: tests, links, contract integrity, repo hygiene
```

Run a single check on a file:

```bash
python3 _tools/hook_check.py draft.md          # invisible marks + surface candidates
python3 _tools/surface_scan.py draft.md --json # candidates only
python3 _tools/audit_report.py before.md after.md
```

The verification report prints three tiers and exits non-zero when a fact or a protected span changed.

## What it does not do

- It does not claim your text is undetectable or that it will pass a detector.
- It does not remove statistical watermarking, pixel watermarking, C2PA manifests, or document metadata.
- It does not claim human authorship.
- A clean scan is not a pass. The scanners are markers, not judges.
- The discourse audit is a model reading text against published population-level tendencies. It is not a measurement.

## Repository layout

```
SKILL.md          entry point, routes to one stage
CONTEXT.md        the pipeline map
stages/           five contracts, each with Inputs, Process, Outputs, Check
_shared/          voice, lexicon, provenance, vendor record
_templates/       brief, audit, report, run folder
_tools/           seven deterministic scripts
tests/            145 tests, standard library only
```

The `_` prefix marks internal shelves of the skill. It is an ICM convention, not a Python packaging convention, and it is explained in [ARCHITECTURE.md](ARCHITECTURE.md).

## Testing

The suite is the standard library's `unittest`, so a clone runs anywhere:

```bash
python3 -m unittest discover -s tests -v
```

Two gates go further than unit tests. `scripts/check.sh` resolves every path a contract names and verifies the catalog counts (26 patterns, 10 narrative dimensions, 30 core features, 5 model fingerprints, 7 modes). `tests/test_repo_hygiene.py` proves the repository carries no invisible characters, no personal paths, and no forbidden claims.

## Attribution

The 26 surface patterns are adapted from [blader/humanizer](https://github.com/blader/humanizer) (MIT, (c) 2025 Siqi Chen). Two files from [guillaumemeyer/watermarks-remover](https://github.com/guillaumemeyer/watermarks-remover) are vendored unmodified, with their license (MIT, (c) 2026 Guillaume Meyer and contributors). The discourse taxonomy follows StoryScope (arXiv:2604.03136). Full details in [NOTICE](NOTICE).

## License

MIT. See [LICENSE](LICENSE).
