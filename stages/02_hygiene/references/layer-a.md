# Layer A: deterministic invisible-mark hygiene

One job: remove invisible carriers without touching protected spans.

## What it removes

The vendored scripts from `guillaumemeyer/watermarks-remover` (MIT) handle:

- Zero-width characters: U+200B, U+200C, U+200D, word joiner, invisible
  operators.
- Bidi controls: LRM, RLM, embeddings, overrides, isolates.
- Soft hyphens, combining grapheme joiners, tag characters.
- Exotic spaces: no-break, en/em/thin/hair, ideographic.
- Optional: Cyrillic/fullwidth confusables (`--aggressive-homoglyphs`), NFKC
  normalization (`--nfkc`), emoji-glue stripping (`--strip-emoji-glue`).

## What it does not remove

- Em dashes and en dashes. Those are surface choices; stage 03 handles them.
- Curly quotes. Those are typography; stage 03 handles them.
- Statistical (token-sampling) watermarks. The upstream project calls its
  paraphrase layer "best-effort" and does not claim removal.
- Pixel watermarks, C2PA, EXIF, XMP, or document metadata. The upstream file
  layer handles some of these; this skill's default pass does not.
- Anything inside a protected span. Code, URLs, frontmatter, citations, and
  quoted speech stay byte-identical.

## Commands

```bash
python3 _tools/layer_a.py inspect draft.md --json
python3 _tools/layer_a.py clean draft.md -o draft.cleaned.md --json
python3 _tools/layer_a.py inspect draft.cleaned.md --json
```

The `inspect` command masks protected spans by default, so the report is
about the text that may change. Use `--no-protected` only when you want the
raw file report.

## Check

`inspect` on the cleaned text must report `suspicious_total: 0` outside
protected spans. The cleaned file must be idempotent: a second `clean` changes
nothing. `protected_spans.py check` must report `ok: true`.

## Honest limit

Layer A is provenance hygiene, not authorship. Removing an invisible
character does not make a text human-written, and the skill must not say it
does.
