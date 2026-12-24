#!/usr/bin/env bash
# The object reading's arithmetic: what counts as a fault, what the reader is asked to correct, and which row decides.
set -euo pipefail
cd "$(dirname "$0")/.."
tool=$PWD/skills/aims-guide/assets/design_reading.py
dir=$(mktemp -d); trap 'rm -rf "$dir"' EXIT
export PYTHONDONTWRITEBYTECODE=1
fail() { echo "[FAIL] $1"; exit 1; }

cat > "$dir/good" <<'R'
thing T1: ok | Shop
thing T2: ok | Order
object Shop: thing | -
object Order: thing | -
object Money: value | -
need N1: ok | Shop.sell
1 the shop    Shop
2 one sale    Order, Payment
Shop (1) → Order (2)    orders
Order (2) → Payment (2)    pays
link Order → Payment: needed | an order is paid
step S1.1: ok | Shop
R
sed -e 's/thing T2: ok/thing T2: missing/' -e 's/object Order: thing/object Order: no-thing/' -e '/^link/d' \
    -e 's/^Order (2) → Payment/Payment (2) → Shop (1)    owner\nOrder (2) → Payment/' "$dir/good" > "$dir/bad"
echo 'word Shop.sell: heard | "row_id"' >> "$dir/bad"

out=$(python3 "$tool" "$dir/good" 2>&1)
[ "$(tail -1 <<<"$out" | tr -s ' ' | sed 's/^.*good //')" = "0 of 2 0 of 2 0 of 1 0 of 2 0 of 2 0 of 1" ] || fail "sound reading: $out"
out=$(python3 "$tool" "$dir/bad" 2>&1)
grep -q "Order → Payment: sideways, and not judged" <<<"$out" || fail "an unjudged sideways link passed: $out"
grep "/bad" <<<"$out" | tr -s ' ' | grep -q "1 of 2 1 of 2 0 of 1 1 of 3 1 of 2 0 of 1" || fail "faulty reading: $out"
python3 "$tool" "$dir/good" "$dir/good" --against "$dir/bad" "$dir/bad" 2>/dev/null | grep -q "better: the first design, by things" || fail "comparison"
python3 "$tool" "$dir/good" "$dir/bad" --against "$dir/bad" "$dir/good" 2>/dev/null | grep -q "no row separates" || fail "readings that overlap must not decide"
echo "[PASS] design reading tool"
