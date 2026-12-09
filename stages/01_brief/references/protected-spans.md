# Protected spans

One job: name what must not change before the rewrite starts.

## Deterministic spans

`_tools/protected_spans.py` finds these without judgment:

| Kind | Examples | Rule |
|---|---|---|
| `frontmatter` | YAML at the top of a file | Byte-identical |
| `fenced_code` | triple-backtick or triple-tilde blocks | Byte-identical |
| `inline_code` | `` `name()` `` | Byte-identical |
| `url` | `https://example.com/path?q=1` | Byte-identical |
| `citation` | `[12]`, `(Smith, 2024)` | Byte-identical |
| `quote` | `"exact words"`, curly equivalents | Byte-identical |

Single-quoted speech is not auto-detected: an apostrophe in a contraction looks
the same as an opening quote, and a naive span would swallow the text between
them. Add single-quoted speech as a manual span when it must not change.

## Manual spans

The brief may add:

- A user-marked span ("keep this paragraph").
- A legal or compliance sentence.
- A product name, tagline, or slogan with an approved wording.
- A quoted passage the writer is not allowed to alter.

Record each manual span with its exact text or a unique start/end phrase.
Do not use a manual span to protect the whole document; if nothing may
change, there is no writing task.

## What is not protected

- Ordinary prose, even if it is good.
- Em dashes, curly quotes, and stock words. These are surface choices, not
  protected facts. The voice rule can preserve a dash rate; that is a
  rewrite decision, not a protected span.
- Numbers and names in ordinary prose. `fact_diff.py` checks them; they are
  not frozen in place.

## Check

List every span before stage 02. After stage 05, `protected_spans.py check`
must report `ok: true`. If a span legitimately changed, the brief must say
why, and the report must record it.
