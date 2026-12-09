# 01_brief - decide the writing job

One job: decide the mode, ownership, protected spans, and feature set before
any text changes.

## Inputs
- Working (this run): the user's request and draft.
- Reference (every run): `references/mode-matrix.md`
- Reference (every run): `references/protected-spans.md`
- Reference (every run): `../../_shared/provenance.md`

Do NOT load: the surface catalog, the discourse taxonomy, or the tools.

## Process
1. If there is no draft and no assignment, ask for one.
2. Classify the mode: fiction, essay, technical, academic, business,
   social-email, or mixed. If mixed, name the dominant mode and the secondary.
3. Confirm ownership: user-authored, commissioned, or third-party. If the task
   is to disguise third-party authorship, stop and state the limit.
4. List protected spans: code fences, inline code, URLs, frontmatter,
   citations, quoted speech, user-marked spans.
5. Select the applicable dimensions from the mode matrix. Skip features the
   matrix marks `skip`; do not force them.

## Outputs
- Chat mode: a brief in the model's working context.
- Audit mode: the `brief` section of `run.md`.

## Check
The mode is one of the seven; ownership is explicit; protected spans are
listed; if evasion was requested, the run stopped with the limit stated.
