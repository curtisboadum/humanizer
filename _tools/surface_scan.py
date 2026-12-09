#!/usr/bin/env python3
# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Deterministic candidate finder for the 26 surface patterns.

This is a marker, not a judge. It finds candidates; the stage 03 contract
decides what to rewrite. Standard library only.

The scan is prose-only. Fenced code, frontmatter, inline code, and URLs are
blanked before matching, because the surface rules do not apply inside them.
Blanking preserves offsets and line numbers.

    python3 _tools/surface_scan.py FILE [--json]
    python3 _tools/surface_scan.py --stdin [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEXICON = HERE.parent / "_shared" / "lexicon.json"
sys.path.insert(0, str(HERE))

import protected_spans  # noqa: E402

PROSE_EXCLUDED = {"frontmatter", "fenced_code", "inline_code", "url"}

INVISIBLE = re.compile(r"[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")
EXOTIC_SPACE = re.compile(r"[\u00a0\u2000-\u200a\u202f\u205f\u3000]")
DASH = re.compile(r"[\u2014\u2013]")
CURLY = re.compile(r"[\u201c\u201d\u2018\u2019]")
# Pattern 19 accepts both forms: the colon inside the bold span (the catalog's
# own example, `- **User Experience:** text`) and after it (`- **Label**: text`).
BOLD_LABEL = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\*\*(?:[^*]+:\*\*|[^*]+\*\*\s*:)")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
SENTENCE = re.compile(r"[^.!?]+[.!?]?")


def _load_lexicon() -> dict:
    return json.loads(LEXICON.read_text(encoding="utf-8"))


def _add(findings: list[dict], pattern: str, line: int, excerpt: str, detail: str, severity: str) -> None:
    findings.append(
        {
            "pattern": pattern,
            "line": line,
            "excerpt": excerpt.strip()[:160],
            "detail": detail,
            "severity": severity,
        }
    )


@lru_cache(maxsize=None)
def _phrase_re(phrase: str) -> re.Pattern[str]:
    """Match a trigger phrase on word edges, not inside a longer word.

    Substring matching read "not just" inside "cannot justify" and "not
    justified". Word edges are added only where the phrase actually ends on a
    word character, so punctuated triggers ("honestly?", "overall,") still
    match.
    """
    pattern = re.escape(phrase)
    if phrase[:1].isalnum():
        pattern = r"\b" + pattern
    if phrase[-1:].isalnum():
        pattern += r"\b"
    return re.compile(pattern, re.I)


def _severity(group: str, hits: list[str]) -> str:
    if group == "vague_connection":
        return "weak"
    # A single ordinary "offers" or "features" is a marker, not a verdict.
    if group == "avoiding_is" and len(hits) < 2:
        return "weak"
    return "strong"


def _title_case_ratio(heading: str) -> float:
    words = [word for word in re.findall(r"[A-Za-z][A-Za-z'-]*", heading)]
    if len(words) < 3:
        return 0.0
    capitalized = sum(1 for word in words if word[0].isupper())
    return capitalized / len(words)


def scan(text: str, lexicon: dict | None = None) -> list[dict]:
    if lexicon is None:
        lexicon = _load_lexicon()
    findings: list[dict] = []
    raw_lines = text.splitlines()
    lines = protected_spans.blank_spans(text, PROSE_EXCLUDED).splitlines()

    for index, line in enumerate(lines, start=1):
        excerpt = raw_lines[index - 1]
        if INVISIBLE.search(line):
            _add(findings, "invisible_char", index, excerpt, "invisible Unicode character", "strong")
        if EXOTIC_SPACE.search(line):
            _add(findings, "exotic_space", index, excerpt, "non-standard space", "weak")
        if DASH.search(line) or " -- " in line:
            count = len(DASH.findall(line)) + line.count(" -- ")
            _add(
                findings,
                "em_dash",
                index,
                excerpt,
                f"{count} dash(es)",
                "strong" if count >= 2 else "weak",
            )
        if CURLY.search(line):
            _add(findings, "curly_quote", index, excerpt, "curly quotation mark", "weak")
        if BOLD_LABEL.match(line):
            _add(findings, "bold_label", index, excerpt, "bold label on a list item", "weak")

        stock_hits = [
            word for word in lexicon.get("stock_words", []) if re.search(rf"\b{re.escape(word)}\b", line, re.I)
        ]
        if stock_hits:
            _add(
                findings,
                "stock_words",
                index,
                excerpt,
                ", ".join(sorted(set(stock_hits))),
                "strong" if len(set(stock_hits)) >= 2 else "weak",
            )

        for group, phrases in lexicon.get("structural_triggers", {}).items():
            hits = [phrase for phrase in phrases if _phrase_re(phrase).search(line)]
            if hits:
                _add(findings, group, index, excerpt, ", ".join(hits), _severity(group, hits))

        heading = HEADING.match(line)
        if heading and _title_case_ratio(heading.group(2)) >= 0.6:
            _add(findings, "title_case_heading", index, excerpt, "most words capitalized", "weak")

    # Repeated sentence openings: three consecutive sentences with the same first word.
    sentences = []
    for index, line in enumerate(lines, start=1):
        for match in SENTENCE.finditer(line):
            sentence = match.group(0).strip()
            if sentence:
                sentences.append((index, sentence))
    run_word = ""
    run_count = 0
    for index, sentence in sentences:
        first = re.match(r"[A-Za-z']+", sentence)
        word = first.group(0).lower() if first else ""
        if word and word == run_word:
            run_count += 1
        else:
            run_word, run_count = word, 1
        if run_count == 3:
            _add(findings, "repeated_openings", index, sentence, f"three sentences start with '{word}'", "weak")

    # Forced triad: three short items joined by commas and "and".
    for index, line in enumerate(lines, start=1):
        for match in re.finditer(r"\b([^,.;]{1,40}),\s*([^,.;]{1,40}),\s*and\s+([^,.;]{1,40})", line):
            items = [item.strip() for item in match.groups()]
            if all(1 <= len(item.split()) <= 4 for item in items):
                _add(findings, "forced_triad", index, line, "three short items in a row", "weak")

    return findings


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="-")
    parser.add_argument("--stdin", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    text = sys.stdin.read() if args.stdin or args.path == "-" else _read(args.path)
    findings = scan(text)
    if args.json:
        print(json.dumps(findings, ensure_ascii=False, indent=2))
    else:
        for finding in findings:
            print(
                f"{finding['line']}: {finding['pattern']} [{finding['severity']}] "
                f"{finding['detail']} :: {finding['excerpt']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
