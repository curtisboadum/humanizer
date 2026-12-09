# Per-model fingerprints

These are diagnostics, never targets. A fingerprint says "if the text reads
like this, check this feature." It does not say "this text was written by
model X," and it must never be used to add a quirk.

Source: StoryScope, Table 17 (arXiv:2604.03136 v6). SHAP is the mean class
SHAP importance; Uniq. is the uniqueness ratio against the next-best class.
The paper publishes the top 5 per source, or all when fewer than 5 qualify.

## Claude

The most distinctive AI profile. Restraint: event intensity escalates less
than any other source, and the narrative voice is the most uniform. Claude
takes a reverent or continuist approach to literary tradition (62% vs. 39–56%
for other sources), favors epilogues, and avoids dream sequences.

| # | Feature | Dimension | SHAP | Uniq. |
|---|---|---|---|---|
| 1 | Strength of event escalation | EVT | 0.402 | 22.4 |
| 2 | Event-type diversity | EVT | 0.491 | 10.7 |
| 3 | Ending temporal scope → epilogue or flash-forward | TMP | 0.096 | 8.9 |
| 4 | Dreams or visions as temporal distortion → no | TMP | 0.116 | 7.7 |
| 5 | Setting mood → uncanny or haunted | SET | 0.059 | 4.6 |

## GPT

Socially oriented storytelling: gossip and rumor as a plot mechanism (64% vs.
44–55%), stories framed as reflections on events from years or decades ago,
ensemble-heavy social networks, more expectation subversion (41% vs. 27–36%),
and ambiguous reconciliations.

| # | Feature | Dimension | SHAP | Uniq. |
|---|---|---|---|---|
| 1 | Role of gossip and rumor → salient | SOC | 0.200 | 22.1 |
| 2 | Narrator temporal distance → distant retrospective | TMP | 0.119 | 6.8 |
| 3 | Reader expectation strategy → subverts | REV | 0.098 | 3.9 |
| 4 | Iterative or habitual narration → no | TMP | 0.144 | 3.2 |
| 5 | Reconciliation or forgiveness → partial or ambiguous | SOC | 0.066 | 2.6 |

## Gemini

Tidy endings, extended denouements, and the bleakest settings (88% tagged
bleak and oppressive). Social trajectory expands; speech is primarily direct;
the global schema is siege or ordeal; naming uses personal names; chronology
uses frequent flashbacks.

| # | Feature | Dimension | SHAP | Uniq. |
|---|---|---|---|---|
| 1 | Protagonist social trajectory → expands | SOC | 0.058 | 5.0 |
| 2 | Balance of speech → primarily direct | PER | 0.119 | 3.6 |
| 3 | Global narrative schema → siege or ordeal | EVT | 0.037 | 3.5 |
| 4 | Naming practice → named personal name | AGENT | 0.033 | 3.2 |
| 5 | Global chronological structure → frequent flashbacks | TMP | 0.060 | 3.1 |

## DeepSeek

Front-loads crucial context that other sources leave until later. Narrator
presence is distinctive; emotion is shown through behavioral cues; the text
is oriented toward plot rather than atmosphere; backstory is evenly
interleaved; embedded storytelling scenes are common.

| # | Feature | Dimension | SHAP | Uniq. |
|---|---|---|---|---|
| 1 | Narrator presence or visibility | PER | 0.153 | 4.1 |
| 2 | Emotional expression → behavioral cues | AGENT | 0.069 | 3.6 |
| 3 | Plot vs. atmosphere orientation | SIT | 0.117 | 2.9 |
| 4 | Backstory placement → evenly interleaved | TMP | 0.096 | 2.7 |
| 5 | Embedded storytelling scenes | SIT | 0.078 | 2.2 |

## Kimi

The generic center of the AI distribution: few fingerprints, lowest
attribution F1, no strongly distinctive narrative choices. Its top features
are in-action character introduction, in medias res entry, and no explicit
trait labeling.

| # | Feature | Dimension | SHAP | Uniq. |
|---|---|---|---|---|
| 1 | Character introduction → in-action event | AGENT | 0.163 | 3.7 |
| 2 | Narrative entry frame → in medias res | PLT | 0.035 | 3.0 |
| 3 | Explicit trait labeling → no | AGENT | 0.136 | 2.0 |

## Human

Human stories are the most distinctive source (93.0% F1 with style, 88.5%
without). They are also more dispersed: mean distance to the human centroid
is 22% greater than the average AI radius. Human stories are rarer (mean
rarity percentile 0.71 vs. 0.49) and overrepresented in the rarest tail
(24.7% of human stories in the top 10% vs. 7.1% of AI stories).

Human fingerprints include in-dialogue character introduction, single
focalization, no direct narrator address, back-loaded revelation pacing, and
crossover-genre ambition. Do not use rarity as a quality metric or a target;
the paper explicitly warns that human stories are a dispersed region, not a
template.

## How to use a fingerprint

1. Notice the feature in the text.
2. Ask whether the choice does work for this piece.
3. If it is decorative, revise it. If it is intentional, keep it and record
   why.
4. Never add a fingerprint to "sound human." That is the convergence the
   paper measures.
