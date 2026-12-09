---
name: humanizer
description: |
  Use for any writing task: drafting, rewriting, editing, or reviewing prose.
  Runs a five-stage pass (brief, invisible-mark hygiene, surface rewrite,
  discourse audit, verification) that preserves facts, voice, and protected
  spans. Never claims detector evasion or human authorship.
version: 1.0.0
triggers:
  - any writing task
  - any rewrite or edit of prose
  - any request to remove AI tells or invisible marks
deps: []
secrets: []
platforms: [claude-code, codex, opencode]
metadata:
  category: content
  attribution:
    upstream_repos:
      - https://github.com/blader/humanizer
      - https://github.com/guillaumemeyer/watermarks-remover
    paper: https://arxiv.org/abs/2604.03136
    licenses: MIT (both repos)
---

# Humanizer

A writing pass for any prose. This skill is an ICM pipeline: five stages, each
with a contract and a check. Read only the stage you are in.

## Where things live

| Folder | What it holds |
|---|---|
| `stages/01_brief/` | mode, ownership, protected spans, feature set |
| `stages/02_hygiene/` | invisible Unicode, exotic spaces |
| `stages/03_surface/` | the 26 surface patterns |
| `stages/04_discourse/` | 10 narrative dimensions plus STYLE, 30 core features, fingerprints |
| `stages/05_verify/` | fact diff, spans, honest report |
| `_shared/` | voice, lexicon, provenance, vendor notes |
| `_templates/` | brief, audit, report, run |
| `_tools/` | deterministic scripts |
| `tests/` | acceptance harness |

## Route by task

| If the task is | Go to | Load |
|---|---|---|
| Any new writing or rewrite | `stages/01_brief/CONTEXT.md` | `references/mode-matrix.md` |
| Text with invisible marks | `stages/02_hygiene/CONTEXT.md` | `references/layer-a.md` |
| Prose that reads like AI | `stages/03_surface/CONTEXT.md` | `references/surface-patterns.md` |
| Fiction or essay that feels generic | `stages/04_discourse/CONTEXT.md` | `references/discourse-taxonomy.md` |
| Final check before delivery | `stages/05_verify/CONTEXT.md` | `references/verification.md` |

## The one rule

Nothing moves to the next stage until the last one's check passes.

## Hard rules

1. Never claim detector evasion, vendor-watermark removal, or human authorship.
2. Never invent facts, names, quotes, ambiguity, nonlinearity, or quirks.
3. Protected spans are byte-identical.
4. Surface style and discourse structure are audited separately.
5. If ownership is unclear, or the text is third-party and the task is to
   disguise authorship, stop and say so.

## Run modes

- `chat` (default): stages run in-context; return the final text and a short
  report. No files.
- `audit`: copy `_templates/run/` to `.humanizer/<timestamp>/` in the working
  directory; each stage writes its section to `run.md` with a `check:` line.
- `check`: run `_tools/hook_check.py`; report only, never rewrite.

The full pipeline is in `CONTEXT.md`. The harness reads this file as the entry
point; `AGENTS.md` is a one-line pointer.
