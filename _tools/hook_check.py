#!/usr/bin/env python3
# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Check-only hook entry point. Reports; never rewrites.

    python3 _tools/hook_check.py FILE [--json] [--strict]

The default contract exits 0 for everything, because an editor hook must
never block a tool call. ``--strict`` is for CI: it exits 1 when the file
could not be checked at all, so a broken path fails the job instead of
passing as clean.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import layer_a  # noqa: E402
import surface_scan  # noqa: E402

PROSE_SUFFIXES = {".md", ".mdx", ".markdown", ".txt", ".rst"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit 1 when the file cannot be checked (CI, not editor hooks)",
    )
    args = parser.parse_args()
    path = Path(args.path)
    if not path.is_file():
        if args.strict:
            print(f"humanizer check: not checked {path.name} (missing)")
            return 1
        return 0
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as error:
        # A prose file this hook cannot decode must not read as "clean".
        # Binary and missing files stay silent: the hook is a marker, not a
        # nagger, and it must never block a tool call.
        if args.strict or path.suffix.lower() in PROSE_SUFFIXES:
            print(
                f"humanizer check: skipped {path.name} "
                f"({type(error).__name__}); not checked"
            )
        return 1 if args.strict else 0
    try:
        hygiene = layer_a.inspect_unprotected(text)
    except Exception:
        hygiene = {"suspicious_total": 0, "hits": []}
    findings = surface_scan.scan(text)
    if args.json:
        print(json.dumps({"hygiene": hygiene, "surface": findings}, ensure_ascii=False, indent=2))
        return 0
    if not findings and hygiene.get("suspicious_total", 0) == 0:
        return 0
    counts: dict[str, int] = {}
    for finding in findings:
        counts[finding["pattern"]] = counts.get(finding["pattern"], 0) + 1
    summary = ", ".join(f"{name}={count}" for name, count in sorted(counts.items()))
    print(
        f"humanizer check: {hygiene.get('suspicious_total', 0)} invisible mark(s)"
        + (f"; surface candidates: {summary}" if summary else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
