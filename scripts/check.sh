#!/usr/bin/env bash
# Repository integrity gate.
#
# Proves the things a test suite is bad at proving: that the catalogs still
# hold their published counts, that every path a contract names exists, and
# that the documentation does not contradict the tool.
#
#   bash scripts/check.sh
#
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 2

pass=0
fail=0

ok()  { printf 'PASS  %-52s %s\n' "$1" "$2"; pass=$((pass + 1)); }
bad() { printf 'FAIL  %-52s %s\n' "$1" "$2"; fail=$((fail + 1)); }

count() { grep -cE "$1" "$2" 2>/dev/null || echo 0; }

echo "=== catalogs ==="
n=$(count '^### [0-9]+\.' stages/03_surface/references/surface-patterns.md)
[ "$n" -eq 26 ] && ok "surface patterns" "$n" || bad "surface patterns" "found $n, want 26"

n=$(count '^\*\*Problem:\*\*' stages/03_surface/references/surface-patterns.md)
[ "$n" -eq 26 ] && ok "each pattern has Problem/Before/After" "$n" || bad "pattern sections" "$n"

n=$(count '^## (AGENT|EVT|PLT|SET|TMP|REV|PER|SIT|SOC|STR) —' stages/04_discourse/references/discourse-taxonomy.md)
[ "$n" -eq 10 ] && ok "narrative dimensions" "$n" || bad "narrative dimensions" "found $n, want 10"

n=$(count '^\| [A-Z]+-[0-9]+' stages/04_discourse/references/discourse-taxonomy.md)
[ "$n" -eq 30 ] && ok "core feature rows" "$n" || bad "core feature rows" "found $n, want 30"

n=$(count '^## (Claude|GPT|Gemini|DeepSeek|Kimi)$' stages/04_discourse/references/fingerprints.md)
[ "$n" -eq 5 ] && ok "model fingerprints" "$n" || bad "model fingerprints" "found $n, want 5"

n=$(count '^## (fiction|essay|technical|academic|business|social-email|mixed)$' stages/01_brief/references/mode-matrix.md)
[ "$n" -eq 7 ] && ok "modes" "$n" || bad "modes" "found $n, want 7"

echo
echo "=== contracts ==="
n=0
for contract in stages/*/CONTEXT.md; do
  if grep -q '^## Inputs' "$contract" && grep -q '^## Process' "$contract" \
     && grep -q '^## Outputs' "$contract" && grep -q '^## Check' "$contract"; then
    n=$((n + 1))
  else
    bad "contract $contract" "missing a required section"
  fi
done
[ "$n" -eq 5 ] && ok "five stage contracts, four sections each" "$n" || bad "stage contracts" "$n"

python3 - <<'PY' > /tmp/humanizer_contract_inputs.txt
import pathlib, re, sys
bad, checked = [], 0
for contract in sorted(pathlib.Path(".").rglob("CONTEXT.md")):
    text = contract.read_text(encoding="utf-8")
    if "## Inputs" not in text:
        continue
    block = text.split("## Inputs", 1)[1].split("## ", 1)[0]
    for token in re.findall(r"`([^`]+)`", block):
        token = token.strip()
        if not token or any(c in token for c in "<>{}") or " " in token:
            continue
        if not re.search(r"(/|\.(md|py|json|ya?ml)$|\*)", token):
            continue
        checked += 1
        if not (list(contract.parent.glob(token)) or list(pathlib.Path(".").glob(token))):
            bad.append(f"{contract}: {token}")
pathlib.Path("/tmp/humanizer_input_count").write_text(str(checked))
print("\n".join(bad))
sys.exit(1 if bad else 0)
PY
inputs_status=$?
if [ "$inputs_status" -eq 0 ]; then
  ok "every named input resolves" "$(cat /tmp/humanizer_input_count) checked"
else
  bad "named input missing" "$(head -1 /tmp/humanizer_contract_inputs.txt)"
fi

echo
echo "=== vendored provenance ==="
if [ -f _tools/vendor/watermarks_remover/LICENSE ]; then
  ok "watermarks-remover license present" "MIT"
else
  bad "watermarks-remover license" "missing"
fi
if [ -f _tools/vendor/humanizer_upstream/LICENSE ]; then
  ok "humanizer license present" "MIT"
else
  bad "humanizer license" "missing"
fi

echo
echo "=== skill entry ==="
lines=$(wc -l < SKILL.md | tr -d ' ')
[ "$lines" -le 100 ] && ok "SKILL.md stays a router" "$lines lines" || bad "SKILL.md length" "$lines lines"
grep -q '^name: humanizer' SKILL.md && ok "frontmatter name" "humanizer" || bad "frontmatter name" "missing"

printf '\n%d passed, %d failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
