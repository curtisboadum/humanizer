#!/usr/bin/env bash
# Walk the pipeline on the bundled samples.
#
#   bash scripts/demo.sh
#
# The demo never ships a hidden character in the repository. It copies
# examples/before.md and appends one at run time, so the detector has
# something real to find without polluting the source tree.
#
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 2

BEFORE=examples/before.md
AFTER=examples/after.md
REGRESSED=examples/regressed.md
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

rule() { printf '\n\033[1m%s\033[0m\n' "$1"; }

rule "01 brief: protected spans in the draft"
python3 _tools/protected_spans.py list "$BEFORE"

rule "02 hygiene: invisible characters"
cp "$BEFORE" "$TMP/dirty.md"
printf '\xe2\x80\x8b' >> "$TMP/dirty.md"
python3 _tools/layer_a.py inspect "$TMP/dirty.md" | head -5
python3 _tools/layer_a.py clean "$TMP/dirty.md" -o "$TMP/clean.md"
python3 _tools/layer_a.py inspect "$TMP/clean.md" | head -2

rule "03 surface: candidates in the draft"
python3 _tools/surface_scan.py "$BEFORE"

rule "03 surface: candidates after the rewrite"
python3 _tools/surface_scan.py "$AFTER"

rule "05 verify: the report for a faithful rewrite"
python3 _tools/audit_report.py "$BEFORE" "$AFTER" || true

rule "05 verify: a rewrite that changed a quantity"
python3 _tools/fact_diff.py "$AFTER" "$REGRESSED"
echo "exit code: $?"
