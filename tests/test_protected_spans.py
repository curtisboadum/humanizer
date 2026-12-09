# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Protected spans: code, URLs, frontmatter, citations, and quoted speech."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))

import protected_spans  # noqa: E402


SAMPLE = """---
title: Test
tags: [a, b]
---

Outside text with a URL https://example.com/path?q=1 and `inline_code()`.

```python
def f():
    return "zero\u200bwidth"
```

A citation (Smith, 2024) and a bracket [12]. A quote: "keep this exactly".
"""


class TestProtectedSpans(unittest.TestCase):
    def test_finds_frontmatter(self) -> None:
        spans = protected_spans.find_spans(SAMPLE)
        kinds = {kind for _, _, kind in spans}
        self.assertIn("frontmatter", kinds)

    def test_finds_fenced_code(self) -> None:
        spans = protected_spans.find_spans(SAMPLE)
        kinds = {kind for _, _, kind in spans}
        self.assertIn("fenced_code", kinds)

    def test_fence_closed_by_longer_marker(self) -> None:
        text = "```\ncode\n````\n"
        spans = [span for span in protected_spans.find_spans(text) if span[2] == "fenced_code"]
        self.assertEqual(len(spans), 1)
        start, end, _kind = spans[0]
        self.assertEqual(text[start:end], text)

    def test_unclosed_fence_runs_to_end(self) -> None:
        text = "Before.\n\n```\ncode\nmore\n"
        spans = [span for span in protected_spans.find_spans(text) if span[2] == "fenced_code"]
        self.assertEqual(len(spans), 1)
        start, end, _kind = spans[0]
        self.assertEqual(text[start:end], "```\ncode\nmore\n")

    def test_indented_fence_is_found(self) -> None:
        text = "  ```python\n  x = 1\n  ```\n"
        spans = [span for span in protected_spans.find_spans(text) if span[2] == "fenced_code"]
        self.assertEqual(len(spans), 1)
        start, end, _kind = spans[0]
        self.assertEqual(text[start:end], text)

    def test_four_space_indent_is_not_a_fence(self) -> None:
        text = "    ```\n    code\n    ```\n"
        spans = [span for span in protected_spans.find_spans(text) if span[2] == "fenced_code"]
        self.assertEqual(spans, [])

    def test_finds_inline_code(self) -> None:
        spans = protected_spans.find_spans(SAMPLE)
        kinds = {kind for _, _, kind in spans}
        self.assertIn("inline_code", kinds)

    def test_finds_url(self) -> None:
        spans = protected_spans.find_spans(SAMPLE)
        kinds = {kind for _, _, kind in spans}
        self.assertIn("url", kinds)

    def test_finds_citation(self) -> None:
        spans = protected_spans.find_spans(SAMPLE)
        kinds = {kind for _, _, kind in spans}
        self.assertIn("citation", kinds)

    def test_finds_quoted_speech(self) -> None:
        spans = protected_spans.find_spans(SAMPLE)
        kinds = {kind for _, _, kind in spans}
        self.assertIn("quote", kinds)

    def test_masking_reassembles_identical(self) -> None:
        spans = protected_spans.find_spans(SAMPLE)
        masked, originals = protected_spans.mask(SAMPLE, spans)
        restored = protected_spans.unmask(masked, originals)
        self.assertEqual(restored, SAMPLE)

    def test_blanking_preserves_length_and_newlines(self) -> None:
        blanked = protected_spans.blank_spans(
            SAMPLE, {"frontmatter", "fenced_code", "inline_code", "url"}
        )
        self.assertEqual(len(blanked), len(SAMPLE))
        self.assertEqual(blanked.count("\n"), SAMPLE.count("\n"))
        self.assertNotIn("inline_code()", blanked)
        self.assertNotIn("https://example.com", blanked)
        self.assertIn("Outside text with a URL", blanked)

    def test_blanking_only_named_kinds(self) -> None:
        blanked = protected_spans.blank_spans(SAMPLE, {"url"})
        self.assertNotIn("https://example.com", blanked)
        self.assertIn("inline_code()", blanked)
        self.assertIn('"keep this exactly"', blanked)

    def test_check_passes_when_spans_unchanged(self) -> None:
        report = protected_spans.check(SAMPLE, SAMPLE)
        self.assertTrue(report["ok"])
        self.assertEqual(report["changed"], [])

    def test_check_fails_when_code_changes(self) -> None:
        final = SAMPLE.replace('return "zero\u200bwidth"', 'return "changed"')
        report = protected_spans.check(SAMPLE, final)
        self.assertFalse(report["ok"])
        self.assertTrue(report["changed"])


if __name__ == "__main__":
    unittest.main()
