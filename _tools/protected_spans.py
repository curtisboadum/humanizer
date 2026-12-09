#!/usr/bin/env python3
# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Identify and check spans that must not change: code, URLs, frontmatter,
citations, and quoted speech.

Standard library only. Importable or runnable:

    python3 _tools/protected_spans.py list FILE --json
    python3 _tools/protected_spans.py check ORIGINAL FINAL --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\r?\n.*?\r?\n---(?:\r?\n|\Z)", re.S)
INLINE = re.compile(r"`[^`\n]+`")
URL = re.compile(r"https?://[^\s<>\"')\]]+")
CITATION = re.compile(r"\[\d{1,3}\]|\([A-Z][A-Za-z.\-]+(?:\s+(?:et al\.|and|&)\s+[A-Z][A-Za-z.\-]+)?,?\s+\d{4}[a-z]?\)")
QUOTE = re.compile(r'"[^"\n]{1,400}"|\u201c[^\u201d\n]{1,400}\u201d')

# Longer, higher-priority spans win when two candidates overlap.
PRIORITY = {
    "frontmatter": 6,
    "fenced_code": 5,
    "inline_code": 4,
    "url": 3,
    "citation": 2,
    "quote": 1,
}


def _fenced_spans(text: str) -> list[tuple[int, int, str]]:
    """Line-based fenced-code spans.

    Supports up to three spaces of indent, closing markers at least as long as
    the opener, and an unclosed fence that runs to the end of the document.
    """
    spans: list[tuple[int, int, str]] = []
    opened: tuple[str, int, int] | None = None
    offset = 0
    for line in text.splitlines(keepends=True):
        content = line.rstrip("\r\n")
        stripped = content.lstrip(" ")
        indent = len(content) - len(stripped)
        match = re.match(r"(`{3,}|~{3,})(.*)$", stripped) if indent <= 3 else None
        if opened is None:
            if match:
                marker, info = match.groups()
                if not (marker[0] == "`" and "`" in info):
                    opened = (marker[0], len(marker), offset)
        else:
            char, length, start = opened
            if match:
                marker, rest = match.groups()
                if marker[0] == char and len(marker) >= length and rest.strip() == "":
                    spans.append((start, offset + len(line), "fenced_code"))
                    opened = None
        offset += len(line)
    if opened is not None:
        spans.append((opened[2], len(text), "fenced_code"))
    return spans


def _candidates(text: str) -> list[tuple[int, int, str]]:
    found: list[tuple[int, int, str]] = []
    for match in FRONTMATTER.finditer(text):
        found.append((match.start(), match.end(), "frontmatter"))
    found.extend(_fenced_spans(text))
    for match in INLINE.finditer(text):
        found.append((match.start(), match.end(), "inline_code"))
    for match in URL.finditer(text):
        found.append((match.start(), match.end(), "url"))
    for match in CITATION.finditer(text):
        found.append((match.start(), match.end(), "citation"))
    for match in QUOTE.finditer(text):
        found.append((match.start(), match.end(), "quote"))
    return found


def _overlaps(a: tuple[int, int, str], b: tuple[int, int, str]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def find_spans(text: str) -> list[tuple[int, int, str]]:
    """Return non-overlapping (start, end, kind) spans, longest first."""
    candidates = sorted(
        _candidates(text),
        key=lambda span: (-(span[1] - span[0]), -PRIORITY[span[2]], span[0]),
    )
    accepted: list[tuple[int, int, str]] = []
    for candidate in candidates:
        if not any(_overlaps(candidate, existing) for existing in accepted):
            accepted.append(candidate)
    return sorted(accepted, key=lambda span: span[0])


def _token(index: int, text: str) -> str:
    token = f"__HUMANIZER_PROTECTED_{index:04d}__"
    while token in text:
        token = f"_{token}_"
    return token


def mask(text: str, spans: list[tuple[int, int, str]] | None = None) -> tuple[str, list[tuple[str, str]]]:
    """Replace protected spans with ASCII tokens. Return (masked, originals)."""
    if spans is None:
        spans = find_spans(text)
    pieces: list[str] = []
    originals: list[tuple[str, str]] = []
    cursor = 0
    for index, (start, end, _kind) in enumerate(spans):
        pieces.append(text[cursor:start])
        token = _token(index, text)
        originals.append((token, text[start:end]))
        pieces.append(token)
        cursor = end
    pieces.append(text[cursor:])
    return "".join(pieces), originals


def unmask(masked: str, originals: list[tuple[str, str]]) -> str:
    restored = masked
    for token, original in originals:
        restored = restored.replace(token, original)
    return restored


def blank_spans(text: str, kinds: set[str] | None = None) -> str:
    """Replace protected spans with spaces, preserving length and newlines.

    Unlike ``mask``, this keeps every offset and line break intact, so a
    line-oriented scanner can run on the result without losing line numbers.
    ``kinds`` limits which span kinds are blanked; ``None`` blanks all.
    """
    spans = find_spans(text)
    if kinds is not None:
        spans = [span for span in spans if span[2] in kinds]
    if not spans:
        return text
    characters = list(text)
    for start, end, _kind in spans:
        for index in range(start, end):
            if characters[index] not in "\r\n":
                characters[index] = " "
    return "".join(characters)


def _span_texts(text: str) -> list[tuple[str, str]]:
    return [(kind, text[start:end]) for start, end, kind in find_spans(text)]


def check(original: str, final: str) -> dict:
    """Check that every protected span in the original survives in the final."""
    before = _span_texts(original)
    after = _span_texts(final)
    after_values = {value for _kind, value in after}
    changed: list[str] = []
    for kind, value in before:
        if value not in after_values:
            changed.append(f"{kind}: {value[:80]!r}")
    before_counts: dict[str, int] = {}
    after_counts: dict[str, int] = {}
    for kind, _value in before:
        before_counts[kind] = before_counts.get(kind, 0) + 1
    for kind, _value in after:
        after_counts[kind] = after_counts.get(kind, 0) + 1
    for kind, count in before_counts.items():
        if after_counts.get(kind, 0) < count:
            changed.append(f"{kind}: count {count} -> {after_counts.get(kind, 0)}")
    return {
        "ok": not changed,
        "changed": changed,
        "original_spans": len(before),
        "final_spans": len(after),
    }


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    list_cmd = sub.add_parser("list", help="List protected spans")
    list_cmd.add_argument("path")
    list_cmd.add_argument("--json", action="store_true")

    check_cmd = sub.add_parser("check", help="Check that spans survived a rewrite")
    check_cmd.add_argument("original")
    check_cmd.add_argument("final")
    check_cmd.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.command == "list":
        text = _read(args.path)
        spans = [
            {"start": start, "end": end, "kind": kind, "text": text[start:end]}
            for start, end, kind in find_spans(text)
        ]
        if args.json:
            print(json.dumps(spans, ensure_ascii=False, indent=2))
        else:
            for span in spans:
                print(f"{span['kind']}: {span['text'][:100]!r}")
        return 0

    report = check(_read(args.original), _read(args.final))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("ok" if report["ok"] else "changed:")
        for item in report["changed"]:
            print(f"- {item}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
