# Provenance and responsible use

One job: keep ownership, disclosure, and honest limits explicit.

## Ownership

- The user must own the text or have permission to edit it.
- If ownership is unclear, ask before rewriting.
- If the task is to disguise third-party authorship, stop. Editing someone
  else's work to hide that they wrote it is out of scope.

## Third-party material

- `blader/humanizer` v4.0.0, commit `a32f244` (MIT): the 26 surface patterns
  in `stages/03_surface/references/surface-patterns.md`, adapted. License:
  `_tools/vendor/humanizer_upstream/LICENSE`.
- `guillaumemeyer/watermarks-remover`, commit `2db3036` (MIT): the Layer A
  scripts in `_tools/vendor/watermarks_remover/`. License alongside them.
- arXiv 2604.03136 (StoryScope): the discourse taxonomy in
  `stages/04_discourse/references/discourse-taxonomy.md` is derived from its
  published tables. No paper code is vendored.

## What the skill can verify

- Invisible Unicode and exotic spaces removed by the deterministic pass.
- Facts, names, numbers, dates, quotes, URLs, and citations preserved, as
  detected by `fact_diff.py`.
- Protected spans byte-identical.
- Surface tells reduced, as detected by `surface_scan.py`.

## What the skill cannot verify

- That the text was written by a human.
- That a vendor's statistical watermark was removed.
- That the text will pass any detector.
- That the discourse audit's judgments are correct. They are observations
  from a model reading the text, not measurements.

## Required report language

Use three tiers:

1. **Verifiable** - what the scripts confirmed.
2. **Best-effort** - what the rewrite and audit changed, with reasons.
3. **Not established** - authorship, detector evasion, vendor watermark
   removal, and anything the tools cannot see.

Never write "undetectable", "human-written", "bypasses detectors", or
"removes all watermarks". The upstream watermarks-remover project uses the
same limit; keep it.
