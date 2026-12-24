#!/usr/bin/env bash
# The level map tool: directions come from the levels alone, faults in the map are named, a picture is well-formed.
set -u
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
TOOL="$ROOT/skills/aims-guide/assets/level_map.py"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
fail=0
has(){ case "$2" in *"$1"*) ;; *) printf '  FAIL: expected "%s" in:\n%s\n' "$1" "$2" >&2; fail=$((fail + 1));; esac; }

# The example in the shipped guidance is itself a valid map.
out=$(python3 "$TOOL" "$ROOT/skills/aims-guide/references/design-principles.md" --picture "$TMP/a.svg")
has 'down 5, sideways 1, up 1, skip 0, outside 1' "$out"
has 'up: Payment → Order' "$out"
case "$out" in *map:*) printf '  FAIL: fault reported in a sound map:\n%s\n' "$out" >&2; fail=$((fail + 1));; esac
python3 -c 'import sys, xml.dom.minidom as x; x.parse(sys.argv[1])' "$TMP/a.svg" || fail=$((fail + 1))

# A link that calls itself down is still judged by the levels; bad places are named.
cat > "$TMP/bad.txt" <<'MAP'
1 top       A
2 middle    B, C
3 low       D, B
outside     E
shared      M

D (3) -> A (1)    a: AId    down
A (1) -> D (3)    d: D
C (1) -> E (outside)    e: E
A (1) -> X (2)    x: X
M (shared) -> A (1)    a: AId
A (1) -> M (shared)    m: M
E (outside) -> D (3)    d: D
MAP
out=$(python3 "$TOOL" "$TMP/bad.txt")
has 'up: D → A' "$out"
has 'skip: A → D' "$out"
has 'up: M → A' "$out"
has 'outside 2' "$out"
has 'B stands on two levels: 2 and 3' "$out"
has 'C → E: the link gives levels 1 and outside, the list gives 2 and outside' "$out"
has 'A → X: no level holds X' "$out"
has 'B has no link' "$out"

[ "$fail" -eq 0 ] && { echo '[PASS] level map tool'; exit 0; }
echo "[FAIL] $fail level map problem(s)"; exit 1
