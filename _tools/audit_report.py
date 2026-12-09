#!/usr/bin/env python3
# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Build the three-tier verification report for a writing pass.

    python3 _tools/audit_report.py ORIGINAL FINAL [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fact_diff  # noqa: E402
import layer_a  # noqa: E402
import protected_spans  # noqa: E402
import surface_scan  # noqa: E402


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def report(original: str, final: str) -> dict:
    facts = fact_diff.diff(original, final)
    spans = protected_spans.check(original, final)
    hygiene_before = layer_a.inspect_unprotected(original)
    hygiene_after = layer_a.inspect_unprotected(final)
    surface_before = surface_scan.scan(original)
    surface_after = surface_scan.scan(final)

    verifiable = {
        "facts": facts,
        "protected_spans": spans,
        "hygiene": {
            "before": hygiene_before.get("suspicious_total", 0),
            "after": hygiene_after.get("suspicious_total", 0),
        },
        "surface": {
            "before": len(surface_before),
            "after": len(surface_after),
        },
    }
    best_effort = {
        "surface_before": surface_before,
        "surface_after": surface_after,
        "note": "Surface and discourse revisions are judgment calls; the scan lists candidates, not verdicts.",
    }
    not_established = {
        "human_authorship": "not claimed",
        "detector_evasion": "not claimed",
        "vendor_watermark_removal": "not claimed",
        "discourse_judgments": "observations from a model reading the text, not measurements",
    }

    lines = [
        "# Verification report",
        "",
        "## Verifiable",
        "",
        f"- Facts: {'no candidate changes found' if facts['ok'] else 'candidate changes found'}",
        "- Fact check covers: digits, number words, names, quotes, URLs, and citations. It is a heuristic, not a proof.",
        f"- Dropped: {', '.join(facts['dropped']) or 'none'}",
        f"- Added: {', '.join(facts['added']) or 'none'}",
        f"- Changed: {', '.join(facts['changed']) or 'none'}",
        f"- Protected spans: {'ok' if spans['ok'] else 'changed'} ({spans['original_spans']} -> {spans['final_spans']})",
        f"- Invisible marks outside protected spans: {hygiene_before.get('suspicious_total', 0)} -> {hygiene_after.get('suspicious_total', 0)}",
        f"- Surface findings: {len(surface_before)} -> {len(surface_after)}",
        "",
        "## Best-effort",
        "",
        "- Surface and discourse revisions are judgment calls. The scanner lists candidates, not verdicts.",
        "- Kept patterns and their reasons are in the stage 03 change log.",
        "- Discourse flags and dispositions are in the stage 04 audit.",
        "",
        "## Not established",
        "",
        "- Human authorship: not claimed.",
        "- Detector evasion: not claimed.",
        "- Vendor statistical or pixel watermark removal: not claimed.",
        "- Discourse judgments are observations from a model reading the text, not measurements.",
        "",
    ]
    return {
        "verifiable": verifiable,
        "best_effort": best_effort,
        "not_established": not_established,
        "text": "\n".join(lines),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original")
    parser.add_argument("final")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = report(_read(args.original), _read(args.final))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result["text"])
    return 0 if result["verifiable"]["facts"]["ok"] and result["verifiable"]["protected_spans"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
