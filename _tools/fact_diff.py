#!/usr/bin/env python3
# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Compare candidate facts before and after a rewrite.

This is a heuristic guard, not a proof. It compares digits, spelled-out
number words, dates, proper names, quoted strings, URLs, and citations. It
reports dropped, added, and changed items so a human or model can check them.

    python3 _tools/fact_diff.py ORIGINAL FINAL [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import protected_spans  # noqa: E402

NUMBER = re.compile(r"(?<![\w$])(?:\$)?\d[\d,]*(?:\.\d+)?%?")

# Spelled-out quantities are facts too. A digit-only guard passed "two weeks"
# -> "three weeks" and told the reader facts were ok. Runs are matched whole
# ("one million", "nineteen eighty-four") so a magnitude change is one
# candidate, not two unpaired tokens.
_NUMBER_TOKEN = (
    r"(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety"
    r"|nineteen|eighteen|seventeen|sixteen|fifteen|fourteen|thirteen"
    r"|zero|twelve|eleven|ten|nine|eight|seven|six|five|four|three|two|one"
    r"|hundred|thousand|million|billion|trillion|dozen)"
)
NUMBER_WORD = re.compile(
    r"\b" + _NUMBER_TOKEN + r"(?:[-\s]+" + _NUMBER_TOKEN + r")*\b",
    re.I,
)
NAME = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b")
QUOTE = re.compile(r'"([^"\n]{1,400})"|\u201c([^\u201d\n]{1,400})\u201d')
URL = re.compile(r"https?://[^\s<>\"')\]]+")
CITATION = re.compile(
    r"\[\d{1,3}\]|\([A-Z][A-Za-z.\-]+(?:\s+(?:et al\.|and|&)\s+[A-Z][A-Za-z.\-]+)?,?\s+\d{4}[a-z]?\)"
)

STOPWORDS = {
    "a", "an", "and", "as", "at", "but", "by", "for", "from", "he", "her",
    "his", "however", "i", "if", "in", "it", "its", "meanwhile", "my", "now",
    "of", "on", "or", "our", "she", "so", "still", "that", "the", "their",
    "then", "there", "these", "they", "this", "those", "to", "we", "what",
    "when", "where", "which", "while", "who", "why", "with", "without", "yet",
    "you", "your", "after", "before", "during", "since", "until", "because",
    "although", "here", "how", "not", "no", "yes", "one", "two", "three",
}

MASK_KINDS = {"frontmatter", "fenced_code", "inline_code", "url"}

# Capitalized common words that begin a sentence but are not names. Without
# this filter, removing "Great question!" reads as dropping a person named
# Great. The set covers sentence-opening adjectives, imperatives, and
# interjections; a true name at the start of a sentence is still kept.
NON_NAME_STARTERS = {
    "great", "good", "bad", "new", "old", "big", "small", "long", "short",
    "high", "low", "early", "late", "young", "right", "wrong", "true",
    "false", "real", "clear", "easy", "hard", "simple", "important",
    "possible", "likely", "sure", "certain", "able", "available", "free",
    "full", "empty", "open", "closed", "main", "key", "major", "minor",
    "top", "bottom", "next", "previous", "current", "recent", "future",
    "past", "see", "use", "note", "read", "check", "look", "keep", "make",
    "let", "get", "go", "come", "try", "call", "run", "close", "add",
    "remove", "change", "set", "put", "take", "give", "find", "show",
    "tell", "say", "ask", "answer", "start", "stop", "wait", "click",
    "select", "choose", "enter", "type", "write", "send", "save", "load",
    "build", "test", "fix", "update", "install", "yes", "no", "okay",
    "ok", "well", "hi", "hello", "thanks", "thank", "please", "sorry",
    "wow", "oh", "ah", "hmm", "listen", "imagine", "consider", "remember",
    "only", "nobody", "both", "each", "either", "neither", "every", "some",
    "most", "many", "few", "all", "any", "another", "other", "such",
    "instead", "perhaps", "maybe", "usually", "often", "sometimes", "always",
    "never", "again", "also", "just", "even", "somebody", "anybody",
    "everyone", "someone", "anyone", "nothing", "something", "anything",
    "everything", "overall",
}


def _at_sentence_start(text: str, start: int) -> bool:
    prefix = text[:start]
    return re.search(r"(?:^|[.!?][\"')\]]?\s+|\n\s*)$", prefix) is not None


def _mask_for_extraction(text: str) -> str:
    spans = [span for span in protected_spans.find_spans(text) if span[2] in MASK_KINDS]
    masked, _originals = protected_spans.mask(text, spans)
    return masked


def _is_bold_label(text: str, start: int, end: int) -> bool:
    """A `**Label:**` or `**Label**:` span is formatting, not a proper noun.

    Markdown lists give every item a bold label, so a rewrite that turns the
    list into prose reads as having dropped four people. A bold name without a
    colon (`**Acme Corp**`) is still tracked.
    """
    before = text[max(0, start - 2):start]
    after = text[end:end + 4]
    return before == "**" and (after.startswith(":**") or after.startswith("**:"))


def _names(text: str) -> list[str]:
    names = []
    for match in NAME.finditer(text):
        value = match.group(0).strip()
        if _is_bold_label(text, match.start(), match.end()):
            continue
        first = value.split()[0].lower()
        if first in STOPWORDS:
            continue
        if (
            " " not in value
            and _at_sentence_start(text, match.start())
            and first in NON_NAME_STARTERS
        ):
            continue
        names.append(value)
    return names


def _quotes(text: str) -> list[str]:
    values = []
    for match in QUOTE.finditer(text):
        value = (match.group(1) or match.group(2) or "").strip()
        if value:
            values.append(value)
    return values


def _number_word(value: str) -> str:
    return re.sub(r"[-\s]+", " ", value.lower()).strip()


def _number_words(masked: str) -> list[str]:
    values = []
    for match in NUMBER_WORD.finditer(masked):
        value = _number_word(match.group(0))
        # A standalone "one" is an article or a pronoun almost every time
        # ("one of the reasons", "no one knew"). Treating it as a quantity
        # made the guard cry wolf on ordinary prose edits. Inside a run —
        # "one million" — it is a quantity and is kept.
        if value == "one":
            continue
        values.append(value)
    return values


def extract(text: str) -> dict[str, list[str]]:
    masked = _mask_for_extraction(text)
    return {
        "numbers": NUMBER.findall(masked),
        "number_words": _number_words(masked),
        "names": _names(masked),
        "quotes": _quotes(text),
        "urls": URL.findall(text),
        "citations": CITATION.findall(text),
    }


def _diff_list(before: list[str], after: list[str], label: str) -> tuple[list[str], list[str]]:
    before_counter = Counter(before)
    after_counter = Counter(after)
    dropped = list((before_counter - after_counter).elements())
    added = list((after_counter - before_counter).elements())
    return [f"{label}: {value}" for value in dropped], [f"{label}: {value}" for value in added]


def diff(original: str, final: str) -> dict:
    before = extract(original)
    after = extract(final)
    dropped: list[str] = []
    added: list[str] = []
    for label in ("numbers", "number_words", "names", "quotes", "urls", "citations"):
        d, a = _diff_list(before[label], after[label], label)
        dropped.extend(d)
        added.extend(a)

    changed: list[str] = []
    for label in ("numbers", "number_words", "quotes"):
        d = [item.split(": ", 1)[1] for item in dropped if item.startswith(f"{label}: ")]
        a = [item.split(": ", 1)[1] for item in added if item.startswith(f"{label}: ")]
        for old, new in zip(d, a):
            changed.append(f"{label}: {old} -> {new}")
            dropped.remove(f"{label}: {old}")
            added.remove(f"{label}: {new}")

    return {
        "ok": not dropped and not added and not changed,
        "dropped": dropped,
        "added": added,
        "changed": changed,
        "before": before,
        "after": after,
    }


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original")
    parser.add_argument("final")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = diff(_read(args.original), _read(args.final))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("ok" if report["ok"] else "candidate fact changes:")
        for label in ("dropped", "added", "changed"):
            for item in report[label]:
                print(f"- {label}: {item}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
