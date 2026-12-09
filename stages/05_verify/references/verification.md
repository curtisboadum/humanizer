# Verification

One job: turn the five stages into evidence a reader can check.

## Order

Run these from the skill root, against the original and the final text:

```bash
python3 _tools/fact_diff.py original.md final.md --json
python3 _tools/protected_spans.py check original.md final.md --json
python3 _tools/surface_scan.py final.md --json
python3 _tools/audit_report.py original.md final.md
```

`audit_report.py` runs the first three and adds the hygiene counts. Run the
individual commands when one check fails and you need the detail.

## What each check proves

| Check | Proves | Does not prove |
|---|---|---|
| `fact_diff.py` | candidate digits, number words, names, quotes, URLs, and citations survived | that every claim is true, that a paraphrase kept a quantity, or that the rewrite added no new implication |
| `protected_spans.py` | code, URLs, frontmatter, citations, and quoted speech are byte-identical | that ordinary prose kept its meaning |
| `surface_scan.py` | the listed patterns were reduced | that the text is good, or that no tell remains |
| `layer_a.py` | invisible characters and exotic spaces were removed outside protected spans | that a statistical or pixel watermark is gone |

The scanners are heuristics. A clean scan is not a pass; a finding is not a
verdict. Read the text.

## Known blind spots

- `fact_diff.py` ignores a standalone "one", because in prose it is almost
  always a pronoun or an article rather than a count. "One million" and "one
  of" are still covered; "one server" becoming "two servers" is not.
- `protected_spans.py check` compares span content, not position. A fenced
  block that moved down the page still passes, because the contract is that
  the bytes survive, not that they stay put.
- Neither tool reads meaning. A rewrite can keep every number and still
  invert the claim those numbers support.

## Failure handling

- `fact_diff.py` reports a dropped or changed fact: restore it, or record the
  exact reason the brief authorized the change. Never wave it through.
- `protected_spans.py` reports a changed span: restore the span byte-for-byte.
  If the span itself was wrong, fix the original first, then re-run.
- `surface_scan.py` still finds a strong pattern: rewrite it, or record why it
  stays. "It sounds fine" is not a reason; name the work it does.
- `layer_a.py` still finds marks: run `clean` again. If a mark sits inside a
  protected span, leave it and say so.

## The report

Write three tiers, in this order:

1. **Verifiable** - counts and pass/fail from the scripts.
2. **Best-effort** - what the surface rewrite and discourse audit changed,
   with reasons. These are judgments, not measurements.
3. **Not established** - authorship, detector evasion, vendor watermark
   removal, and anything the tools cannot see.

End with the residual tells that were kept and why. A report that lists only
successes is incomplete.

## Honest limit

The discourse audit is a model reading the text against published
population-level tendencies. It is not a measurement, not a classifier, and
not proof of authorship. Say so in the report.
