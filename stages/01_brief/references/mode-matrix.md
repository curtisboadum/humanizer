# Mode matrix

One job: decide which discourse dimensions apply to this piece.

## How to use

1. Pick one mode. If the piece is mixed, name the dominant mode and note the
   secondary.
2. Load only the dimensions marked `high` or `medium` in stage 04.
3. `low` means audit only if the piece is long or the choice is conspicuous.
4. `skip` means do not audit. Do not force a feature the mode does not have.
5. `STYLE` is always `skip` in this matrix: the paper's style dimension is
   stage 03's job. Auditing it here would double-count. `SIT` (situatedness)
   is the tenth narrative dimension and is audited here.

## fiction

Load all narrative dimensions. This is the paper's home mode; the full
30-feature audit applies.

| Dimension | Applicability | Notes |
|---|---|---|
| AGENT | high | Character introduction, emotional expression |
| SOC | high | Relationships, gossip, reconciliation |
| EVT | high | Causal chain, resolution mode |
| PLT | high | Thematic unity, agency, subplots, moral polarity |
| STR | high | Architecture, endings, epilogues |
| SET | high | Setting, sensory density, spatial grounding |
| TMP | high | Chronology, anachrony |
| REV | high | Suspense, surprise, delayed disclosure |
| PER | high | Focalization, dialogue, interior access |
| SIT | high | Theme, intertextuality, reader relationship |
| STYLE | skip | Handled in stage 03 |

## essay

Personal essay, blog, newsletter, opinion. The narrative arc is an argument
or a reflection; the full fiction audit is too much, but plot, time,
revelation, and perspective still matter.

| Dimension | Applicability | Notes |
|---|---|---|
| AGENT | medium | The writer or the subject; check external description |
| SOC | low | Only if relationships are the subject |
| EVT | high | Is the argument a tidy chain with no counterevidence? |
| PLT | high | Thesis unity, counterargument, moral ambivalence |
| STR | high | Does the ending over-resolve? |
| SET | medium | Scene-setting and sensory detail, if used |
| TMP | high | Flashbacks, delayed disclosure, chronology |
| REV | high | Does a fact reframe the opening? |
| PER | high | "You", "we", interior access |
| SIT | high | Thesis explicitness, named references, reader address |
| STYLE | skip | Handled in stage 03 |

## technical

Docs, README, reference, runbook, API guide. The reader wants the answer.
Most narrative features are noise; audit structure and perspective, not
sensory density.

| Dimension | Applicability | Notes |
|---|---|---|
| AGENT | low | Only if the doc introduces a system or a person |
| SOC | skip | No social network to audit |
| EVT | medium | Causal chain: does the how-to omit failure modes? |
| PLT | medium | Is the doc a single tidy path with no branches? |
| STR | high | Section order, headings, navigation |
| SET | skip | Do not add sensory detail to a reference page |
| TMP | low | Only for troubleshooting or migration guides |
| REV | low | Only if the doc withholds a diagnosis for effect |
| PER | medium | "You" in instructions, anthropomorphism |
| SIT | low | Spec references, "as you can see" |
| STYLE | skip | Handled in stage 03 |

## academic

Research prose, papers, literature reviews, reports. The argument is the
plot; evidence and citations are the social network. Audit causal neatness,
counterarguments, and citation explicitness.

| Dimension | Applicability | Notes |
|---|---|---|
| AGENT | medium | How theorists and subjects are introduced |
| SOC | low | Citation networks, if relevant |
| EVT | high | Is the causal story over-neat? |
| PLT | high | Thesis, counterargument, moral polarity |
| STR | high | Section architecture, over-signposting |
| SET | low | Only for ethnographic or humanistic work |
| TMP | medium | Historical framing, anachrony |
| REV | high | Does a finding reframe the literature? |
| PER | high | "We", authorial verdicts, interior access |
| SIT | high | Thematic explicitness, citation strategy, intertextuality |
| STYLE | skip | Handled in stage 03 |

## business

Landing pages, product copy, proposals, marketing email. The plot is the
offer; the social network is the customer. Audit benefit-stacking, false
agency, and tidy resolution, not sensory density.

| Dimension | Applicability | Notes |
|---|---|---|
| AGENT | medium | Customer introduction, product-as-hero |
| SOC | low | Testimonials and social proof, if used |
| EVT | medium | Problem → solution with no tradeoffs |
| PLT | high | Benefit unity, moral framing, agency |
| STR | high | Page architecture, CTA placement |
| SET | low | Only for place-based or sensory products |
| TMP | low | Before/after, then/now |
| REV | medium | Does the reveal earn the claim? |
| PER | medium | "You", "we", reader address |
| SIT | medium | Message explicitness, named proof, reader address |
| STYLE | skip | Handled in stage 03 |

## social-email

LinkedIn, X, DMs, replies, short email. The form is short; most discourse
features are too large. Audit reader address, social dynamics, and whether
the point arrives before the background.

| Dimension | Applicability | Notes |
|---|---|---|
| AGENT | low | Only for profile or story posts |
| SOC | medium | Gossip, relationships, audience |
| EVT | low | Only for story threads |
| PLT | low | Only for long posts |
| STR | low | Only for threads or carousels |
| SET | skip | Sensory detail is usually noise |
| TMP | skip | Chronology is usually linear |
| REV | low | Only for a deliberate reveal |
| PER | medium | "You", "we", direct address |
| SIT | medium | Reader address, references, preaching |
| STYLE | skip | Handled in stage 03 |

## mixed

Name the dominant mode and the secondary. Use the dominant mode's matrix;
load the secondary mode's dimensions only where the piece actually changes
register.

| Dimension | Applicability | Notes |
|---|---|---|
| AGENT | medium | Use the dominant mode's notes |
| SOC | medium | Use the dominant mode's notes |
| EVT | medium | Use the dominant mode's notes |
| PLT | medium | Use the dominant mode's notes |
| STR | medium | Use the dominant mode's notes |
| SET | medium | Use the dominant mode's notes |
| TMP | medium | Use the dominant mode's notes |
| REV | medium | Use the dominant mode's notes |
| PER | medium | Use the dominant mode's notes |
| SIT | medium | Use the dominant mode's notes |
| STYLE | skip | Handled in stage 03 |

## The rule

A `high` dimension is worth a full audit. A `medium` dimension is worth a
targeted check. A `low` dimension is worth a glance. A `skip` dimension is
not audited, and the report should say so rather than pretend it passed.
