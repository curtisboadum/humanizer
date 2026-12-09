# Discourse taxonomy

Adapted from StoryScope, "Investigating idiosyncrasies in AI fiction"
(arXiv:2604.03136 v6). The paper publishes **30 core features** and 75
fingerprint features, not all 304. These are population-level tendencies from
about 4,753-word fiction. A match is a diagnostic, **not a verdict**, and the
skill must never force a feature.

## How to use

1. Load only the dimensions the mode matrix marks `high` or `medium`.
2. Answer each question from the text and record the observed value.
3. Compare to the AI and human tendencies. The numbers are context, not a
   target.
4. Flag only when the choice does no work: an AI-elevated default that is
   decorative, or a human-elevated absence that weakens the piece.
5. Disposition each flag: `keep` (intentional), `revise` (specific edit), or
   `not applicable`.
6. Never invent ambiguity, nonlinearity, named references, or quirks to hit a
   feature. That would create a new convergence.

The 30 rows below are the unique features from Tables 14–16. Three features
appear on both sides in the paper (Reference Explicitness, Subplot
Integration, Emotional Expression); they are one row each, with both
directions recorded. The paper's 20 AI-elevated + 13 human-elevated rows
collapse to 30 unique features for this reason.

## AGENT — who acts

Agents are the characters, their traits, and how the narrative introduces
them. The AI default is external description; the human fingerprint is
introduction in dialogue.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| AGENT-01 | Character Introduction | categorical | What narrative device primarily introduces the central character? | external description; in-action; in-dialogue; inner thought; others' reports | external description 52% | external description 30%; human fingerprint in-dialogue | AI external description |
| AGENT-02 | Emotional Expression | categorical | How are characters' emotions most commonly conveyed? | explicit labels; embodied metaphors; behavioral cues; ambiguous | embodied 81%; explicit labels 8% | embodied 38%; explicit labels 29% | AI embodied; Human explicit labels |

## SOC — social network

Relationships, gossip, reconciliation, and social structure. The published 30
core features contain no SOC row; this dimension is covered by fingerprint
features only. GPT's fingerprint is gossip and rumor as a plot mechanism
(64%), distant retrospective narration, and partial or ambiguous
reconciliation. Do not treat a social story as AI because it has gossip.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| — | No core feature | — | — | — | — | — | Fingerprint only; see `fingerprints.md` |

## EVT — event

Events, causality, and resolution. The AI default is a continuous single
chain that resolves through internal understanding.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| EVT-01 | Causal Chain Continuity | scale | How continuous is the single causal chain from inciting incident to ending? | 1–5 | 4.20 | 3.92 | AI higher |
| EVT-02 | Resolution Mode | categorical | Is the main event chain resolved through internal acceptance or external action? | resolved externally; resolved internally; unresolved | internal understanding 47% | internal understanding 27% | AI internal |

## PLT — plot

Plot shape, agency, subplots, and moral framing. The AI default is a tidy,
protagonist-driven, single-track plot with no subplots and a clear moral
frame.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| PLT-01 | Thematic Unity | scale | To what extent do subplots and flourishes serve a central thematic concern? | 1–5 | 4.74 | 4.41 | AI higher |
| PLT-02 | Agency in Resolution | categorical | Is resolution driven by protagonist's choices or external events? | protagonist choice; mixed; external fate | protagonist choice 69% | protagonist choice 46% | AI protagonist |
| PLT-03 | Subplot Integration | categorical | How directly do subplots echo the central theme? | no subplots; thematically parallel; contrasting; independent | no subplots 79%; parallel 21% | no subplots 57%; parallel 42% | AI no subplots; Human parallel |
| PLT-04 | Moral Polarity Toward Protagonist | categorical | Does the narrative frame the protagonist's choices as morally clear or ambiguous? | clearly positive; ambivalent/mixed; clearly negative | ambivalent 38% | ambivalent 59% | Human ambivalent |

## STR — structure

Document or story architecture. The published 30 core features contain no STR
row; structure is audited through PLT, EVT, and TMP. Fingerprints note that
Gemini produces tidy endings and extended denouements, Claude favors
epilogues, and GPT subverts expectations more often. Do not treat a tidy
ending as proof of AI.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| — | No core feature | — | — | — | — | — | Fingerprint only; see `fingerprints.md` |

## SET — setting

Place, space, sensory description, and environment. This is the largest core
group, and the one most likely to be over-applied to non-fiction. The AI
default is dense sensory writing, olfactory imagery, setting as a
psychological mirror, and fine spatial granularity.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| SET-01 | Setting as Psychological Mirror | scale | To what degree does physical environment mirror characters' inner states? | 1–5 | 4.07 | 3.58 | AI higher |
| SET-02 | Environmental and Ecological Emphasis | scale | How prominent is the natural environment or ecology in the narrative? | 1–5 | 3.21 | 2.83 | AI higher |
| SET-03 | Sensory Modalities | multi | Which sensory modalities does the story most frequently engage? | visual; auditory; olfactory; tactile; gustatory; kinesthetic | olfactory 82% | olfactory 57% | AI olfactory |
| SET-04 | Sensory Density | scale | How dense is sensory description across the narrative? | 1–5 (minimal to lush) | 3.93 | 3.66 | AI higher |
| SET-05 | Spatial Granularity | ordinal | How fine-grained is the story's depiction of physical space? | very low; low; medium; high | 2.53 | 2.27 | AI higher |
| SET-06 | Opening Spatial Grounding | ordinal | How clearly does the opening ground the reader in a specific physical setting? | none or vague; minimal; clear local; clear local and global | 2.33 | 2.12 | AI higher |
| SET-07 | Location Variety Scope | ordinal | How many distinct physical locales does the story inhabit? | single; few; many; multiworld | 1.08 | 1.34 | Human higher |

## TMP — time

Chronology, flashbacks, and temporal framing. The AI default is linear; human
stories use more discontinuity and anachrony.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| TMP-01 | Degree of Chronological Discontinuity | scale | How often does the narrative jump across time? | 1–5 | 2.12 | 2.40 | Human higher |
| TMP-02 | Anachrony Intensity | scale | How heavily does the narrative rely on flashbacks or flash-forwards? | 1–5 (absent to dominant anachronic) | 2.31 | 2.58 | Human higher |

## REV — revelation

Suspense, surprise, and delayed disclosure. The AI default invests before
jeopardy and resolves without forcing a re-reading; human stories stage
revelations that make the reader reinterpret earlier scenes.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| REV-01 | Pre-Threat Character Investment | scale | How much does the story build investment before major jeopardy? | 1–5 | 2.99 | 2.76 | AI higher |
| REV-02 | Depth of Recontextualization After Surprise | scale | How extensively does a revelation force reinterpretation of earlier scenes? | 1–5 (none to complete re-reading) | 2.95 | 3.28 | Human higher |
| REV-03 | Nonlinear Framing for Delayed Disclosure | scale | To what extent does the story use time jumps to stage revelations? | 1–5 (linear to heavily fragmented) | 1.68 | 1.96 | Human higher |

## PER — perspective

Narration, dialogue, interior access, and reader address. The AI default is
deep interior access, philosophical dialogue, and no direct address; human
stories use more dialogue relative to narration and more direct address.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| PER-01 | Dialogue Function | multi | What main functions does dialogue serve? | advance plot; reveal character; worldbuilding; philosophical; comic | philosophical 59% | philosophical 34% | AI philosophical |
| PER-02 | Depth of Interior Access | scale | How deep into characters' inner life does narration go? | 1–5 | 3.93 | 3.67 | AI higher |
| PER-03 | Direct Reader Address | ordinal | How often does the text directly address the reader? | never; occasional asides; frequent or structural | 0.07 | 0.28 | Human higher |
| PER-04 | Dialogue-to-Narration Proportion | scale | What proportion of text is direct dialogue vs. narration? | 1–5 (no dialogue to dialogue dominates) | 2.70 | 2.95 | Human higher |

## SIT — situatedness

Theme, intertextuality, and the story's relationship to its reader. The AI
default is explicit theme, moralizing narration, vague allusions, and no
fourth-wall break. Human stories name their references, balance explicit and
implicit allusions, and acknowledge the reader.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| SIT-01 | Thematic Explicitness and Moralizing | scale | How explicitly does the story articulate its themes or morals? | 1–5 | 3.94 | 3.28 | AI higher |
| SIT-02 | Moral and Philosophical Weighting | scale | How heavily does the story foreground moral or philosophical questions? | 1–5 | 3.68 | 3.26 | AI higher |
| SIT-03 | Narratorial Thematic Commentary | binary | Does the narrator explicitly comment on themes beyond characters' perspectives? | no; yes | yes 77% | yes 52% | AI yes |
| SIT-04 | Reference Explicitness | categorical | Are intertextual gestures primarily explicit or diffuse? | none; explicit named; implicit echoes; balanced mix | implicit 72%; balanced 16% | implicit 50%; balanced 37% | AI implicit; Human balanced |
| SIT-05 | Intertextual Strategy | multi | What kinds of intertextual engagement does the story employ? | explicit named; retelling; pastiche; myth or religion; self-referential | explicit named 24% | explicit named 47% | Human explicit |
| SIT-06 | Fourth-Wall Permeability | ordinal | To what extent does the story break the boundary between story-world and reader? | 1–4 | 0.39 | 0.67 | Human higher |

## STYLE — surface style

The paper's style dimension is deliberately excluded from this audit. Its 47
style-dependent features are handled in stage 03. Auditing them here would
double-count and blur the paper's narrative-only boundary.

| ID | Feature | Type | Question | Options | AI tendency | Human tendency | Direction |
|---|---|---|---|---|---|---|---|
| — | No core feature | — | — | — | — | — | See `stages/03_surface/references/surface-patterns.md` |

## What the numbers mean

- `scale` values are 1–5 means. `ordinal` values are means over integer
  codes. `categorical` and `binary` values are prevalence percentages.
- The AI column averages the five models in the paper (Claude, GPT, Gemini,
  DeepSeek, Kimi). A single model can diverge; see `fingerprints.md`.
- The gap is Human minus AI. Negative gaps are AI-elevated.
- The paper's core model reaches 84.8% macro-F1 on human-vs-AI detection
  using these 30 features. That is a population result, not a per-text
  verdict.

## The five convergence patterns

The paper's §4.1 names the recurring profile:

1. AI over-explains its themes.
2. AI streamlines plot and subverts linearity less.
3. AI over-writes the body and senses.
4. AI engages the outside world less (fewer named references, less reader
   address).
5. AI narrative features are less diverse.

Use these as audit lenses, not as a checklist to invert mechanically.
