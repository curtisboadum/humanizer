# Contributing

Thanks for reading this far. The rules below are the bar this project sets for a change. The history so far is one author and no merged pull requests, so read them as requirements rather than as a description of past practice.

## Test-driven, without exceptions

Every change starts with a failing test.

1. Write the test that would fail if the change were absent, empty, or fake.
2. Run it and keep the failure output. That transcript is the evidence the test is real.
3. Implement.
4. Re-run. Green is not enough on its own; the red step is what proves the test has teeth.

A pull request that says "tests pass" without a red-to-green transcript is not ready for review.

## Gates

```bash
make check
```

That runs:

- `python3 -m unittest discover -s tests -v`
- `python3 _tools/links.py .`
- `bash scripts/check.sh`

A change is done when all three pass from a clean clone.

## Review

Every change is reviewed in a fresh context that did not write it. The reviewer sees the artifacts, not the reasoning that produced them, and is asked to find rules that do not match the behaviour. Reviewers do not edit what they review.

Every finding gets a disposition: fixed, accepted with reason, or rejected with reason. Findings are not dropped silently, and "it looks fine" is not a disposition.

## Scope

Small, reversible changes get a direct fix. Anything that touches more than one stage, the tool boundary, or the public contract gets a written plan first.

If two changes touch the same file, they are one change.

## Style

- Standard library only. A new dependency needs a reason that survives review.
- No network access in the tools or the tests.
- Docstrings state the limit of the function, not just its job.
- Comments explain why a line exists, especially when the line looks odd.
- Markdown uses no em dashes and no curly quotes. The project's own scanner treats them as candidates, and the documentation should not need the excuse.

## Commit messages

Conventional prefixes: `feat(scope)`, `fix(scope)`, `docs(scope)`, `test(scope)`, `chore(scope)`.

The body says why the change exists, not what the diff contains.

## Licensing

By contributing you agree that your contribution is licensed under the MIT License in [LICENSE](LICENSE). Vendored upstream code keeps its own copyright and license, recorded in [NOTICE](NOTICE).
