#!/usr/bin/env python3
# @status Working. Deterministic layer; covered by the test suite.
# @issues None known.
# @todo None.
"""Layer A: invisible Unicode hygiene with protected-span masking.

Wraps the MIT-licensed scripts from guillaumemeyer/watermarks-remover.
The deterministic pass removes invisible/format characters and normalizes
exotic spaces. It does not touch em dashes, curly quotes, statistical
watermarks, or pixel watermarks.

    python3 _tools/layer_a.py inspect FILE [--json]
    python3 _tools/layer_a.py clean FILE -o OUT [--json]
    python3 _tools/layer_a.py inspect --stdin
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor" / "watermarks_remover"
sys.path.insert(0, str(VENDOR))
sys.path.insert(0, str(HERE))

import protected_spans  # noqa: E402
import text_unicode  # noqa: E402
from common import decode_utf8_bom, looks_binary  # noqa: E402


def inspect(text: str, *, aggressive: bool = False, strip_emoji_glue: bool = False) -> dict:
    report = text_unicode.inspect_text(
        text, aggressive=aggressive, strip_emoji_glue=strip_emoji_glue
    )
    return report.to_dict()


def clean(
    text: str,
    *,
    nfkc: bool = False,
    aggressive_homoglyphs: bool = False,
    normalize_spaces: bool = True,
    strip_emoji_glue: bool = False,
    strip_bidi: bool = False,
) -> tuple[str, dict]:
    return text_unicode.clean_text(
        text,
        nfkc=nfkc,
        aggressive_homoglyphs=aggressive_homoglyphs,
        normalize_spaces=normalize_spaces,
        strip_emoji_glue=strip_emoji_glue,
        strip_bidi=strip_bidi,
    )


def clean_with_protected_spans(text: str, **kwargs) -> tuple[str, dict]:
    """Clean only unprotected text; protected spans stay byte-identical."""
    spans = protected_spans.find_spans(text)
    masked, originals = protected_spans.mask(text, spans)
    cleaned_masked, stats = clean(masked, **kwargs)
    cleaned = protected_spans.unmask(cleaned_masked, originals)
    stats["protected_skipped"] = len(originals)
    return cleaned, stats


def inspect_unprotected(text: str, **kwargs) -> dict:
    """Inspect only the text outside protected spans."""
    spans = protected_spans.find_spans(text)
    masked, _originals = protected_spans.mask(text, spans)
    report = inspect(masked, **kwargs)
    report["protected_skipped"] = len(spans)
    return report


def _human_report(report: dict) -> str:
    """Render the inspect dict as the text report a reader can scan.

    `text_unicode.human_report` takes the dataclass, not the dict that
    `inspect` returns, so the old default fell back to JSON.
    """
    lines = [
        f"Length: {report.get('length', 0)} chars",
        f"Suspicious: {report.get('suspicious_total', 0)}",
    ]
    hits = report.get("hits") or []
    if hits:
        lines.append("Hits:")
        for hit in hits:
            samples = hit.get("sample_offsets") or []
            lines.append(
                f"  [{hit.get('kind')}/{hit.get('confidence')}] {hit.get('label')} "
                f"x{hit.get('count')} @ {samples[:5]}"
            )
    for note in report.get("notes") or []:
        lines.append(f"Note: {note}")
    return "\n".join(lines)


def _read_path(path: str) -> str:
    data = Path(path).read_bytes()
    reason = looks_binary(data)
    if reason:
        raise ValueError(f"{path} looks binary ({reason}); refusing to process")
    text, _bom = decode_utf8_bom(data)
    return text


def _read_stdin() -> str:
    data = sys.stdin.buffer.read()
    reason = looks_binary(data)
    if reason:
        raise ValueError(f"stdin looks binary ({reason}); refusing to process")
    text, _bom = decode_utf8_bom(data)
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    inspect_cmd = sub.add_parser("inspect", help="Report invisible characters")
    inspect_cmd.add_argument("path", nargs="?", default="-")
    inspect_cmd.add_argument("--stdin", action="store_true")
    inspect_cmd.add_argument("--json", action="store_true")
    inspect_cmd.add_argument("--aggressive", action="store_true")
    inspect_cmd.add_argument("--strip-emoji-glue", action="store_true")
    inspect_cmd.add_argument("--no-protected", action="store_true")

    clean_cmd = sub.add_parser("clean", help="Remove invisible characters")
    clean_cmd.add_argument("path", nargs="?", default="-")
    clean_cmd.add_argument("--stdin", action="store_true")
    clean_cmd.add_argument("-o", "--output")
    clean_cmd.add_argument("--json", action="store_true")
    clean_cmd.add_argument("--nfkc", action="store_true")
    clean_cmd.add_argument("--aggressive-homoglyphs", action="store_true")
    clean_cmd.add_argument("--strip-emoji-glue", action="store_true")
    clean_cmd.add_argument("--strip-bidi", action="store_true")
    clean_cmd.add_argument("--no-protected", action="store_true")

    args = parser.parse_args()
    try:
        text = _read_stdin() if args.stdin or args.path == "-" else _read_path(args.path)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if args.command == "inspect":
        if args.no_protected:
            report = inspect(
                text,
                aggressive=args.aggressive,
                strip_emoji_glue=args.strip_emoji_glue,
            )
        else:
            report = inspect_unprotected(
                text,
                aggressive=args.aggressive,
                strip_emoji_glue=args.strip_emoji_glue,
            )
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(_human_report(report))
        return 0

    kwargs = {
        "nfkc": args.nfkc,
        "aggressive_homoglyphs": args.aggressive_homoglyphs,
        "strip_emoji_glue": args.strip_emoji_glue,
        "strip_bidi": args.strip_bidi,
    }
    if args.no_protected:
        cleaned, stats = clean(text, **kwargs)
    else:
        cleaned, stats = clean_with_protected_spans(text, **kwargs)

    if args.output:
        Path(args.output).write_text(cleaned, encoding="utf-8")
        # Writing to a file leaves stdout empty, which reads as "nothing
        # happened" to anyone piping the result. Say what was written.
        if not args.json:
            print(
                f"cleaned: {stats.get('removed_count', 0)} removed, "
                f"{stats.get('replaced_count', 0)} replaced -> {args.output}"
            )
    else:
        sys.stdout.write(cleaned)
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, indent=2), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
