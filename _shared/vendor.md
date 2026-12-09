# Vendor provenance

One job: record what was vendored, from where, and under what license.

## blader/humanizer

- Repo: https://github.com/blader/humanizer
- Commit: `a32f24407364c74c812b43c15926d638bee1e072` (2026-11-19)
- License: MIT
- Used for: the 26 surface patterns in
  `stages/03_surface/references/surface-patterns.md`.
- Adaptation: the upstream `SKILL.md` is rewritten as a stage reference; the
  pattern order, examples, and rules are preserved. The upstream file is not
  installed as a second skill.

## guillaumemeyer/watermarks-remover

- Repo: https://github.com/guillaumemeyer/watermarks-remover
- Commit: `2db303663cc9dcc6c502e946db2fa500df285dd3` (2026-12-08)
- License: MIT
- Used for: upstream scripts vendored in
  `_tools/vendor/watermarks_remover/` (`clean_text.py`, `common.py`,
  `inspect_text.py`, `score_stylometry.py`, `text_unicode.py`).
- Used by Layer A: `text_unicode.py` and `common.py` only. `clean_text.py`,
  `inspect_text.py`, and `score_stylometry.py` ship for provenance and are
  not imported by the skill. `score_stylometry.py` is a stylometric
  detector, not a hygiene pass; it is not used, and its output is not
  evidence about authorship.
- Adaptation: `_tools/layer_a.py` wraps `inspect_text` and `clean_text` with
  protected-span masking. The upstream HTTP service and file-metadata layer
  are not required for the default pass.
- Limit: the deterministic pass handles invisible Unicode and space
  homoglyphs, not em dashes, curly quotes, statistical watermarks, or pixel
  watermarks.

## StoryScope

- Paper: https://arxiv.org/abs/2604.03136 (v6)
- Used for: the 10 NarraBench dimensions, 30 core features, per-model
  fingerprints, and the convergence findings in
  `stages/04_discourse/references/`.
- Limit: the paper publishes 30 core features and 75 fingerprint features,
  not all 304. The skill encodes the published 30 + the fingerprint summary
  in Table 17 and says so.
- Limit: the features are population-level correlations from ~4,753-word
  fiction. They are diagnostics, not verdicts, and the skill must not force
  a fixed "human" template.

## ICM

- Method: Interpretable Context Methodology (Van Clief & McDermott,
  arXiv:2603.16021, MIT).
- Used for: the folder structure, contracts, and walk test.
- Source skill: `~/.claude/skills/icm-architect/`.
