# Responsible use

One job: keep the skill inside the line between editing and disguise.

## Ownership

- The writer must own the text or have permission to edit it.
- If ownership is unclear, ask before rewriting.
- If the request is to disguise third-party authorship, stop. Editing
  someone else's work so it reads as if someone else wrote it is out of scope.
- Do not use the skill to misrepresent a source, a quote, or a citation.
  Protected spans exist to prevent exactly that.

## What the skill may claim

- Invisible Unicode and exotic spaces were removed by the deterministic pass.
- Candidate facts, names, numbers, dates, quotes, URLs, and citations were
  compared before and after.
- Protected spans are byte-identical.
- Surface candidates were reduced, as detected by the scanner.
- Discourse flags were dispositioned with reasons.

## What the skill must never claim

- That the text was written by a human.
- That the text is undetectable or will pass a detector.
- That a vendor's statistical watermark, pixel watermark, C2PA manifest, or
  document metadata was removed.
- That the discourse audit is a measurement or a verdict.

Do not use the phrases "undetectable", "human-written", "bypasses detectors",
or "removes all watermarks" in a report. The upstream watermarks-remover
project makes the same limit explicit; keep it.

## Regulated and high-stakes text

- Legal, medical, financial, and safety text: preserve the exact wording of
  disclaimers, warnings, and regulated claims. Treat them as manual protected
  spans in the brief.
- Academic text: never alter a citation, a quotation, or a finding. Rewrite
  only the prose around them.
- Journalism: preserve quotes and attributions exactly. Do not soften a
  sourced claim into an unsourced one.
- Employment, housing, credit, and other regulated copy: check the applicable
  rules before changing a claim. If unsure, stop and ask.

## Privacy

- Do not paste private text into a tool that logs it without the owner's
  permission.
- The skill's scripts run locally and read only the files named on the
  command line.
- Audit runs write to `.humanizer/<timestamp>/` in the working directory.
  Do not commit that folder unless the owner asks.

## The line

The skill makes prose clearer, less templated, and more like the writer's own
voice. It does not make a text something it is not. When a request crosses
that line, say so plainly and stop.
