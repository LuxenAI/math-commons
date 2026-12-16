#!/bin/bash
# Negative controls for kcheck6 on m = 6 (run after run_kcheck6.sh; one process at a time).
# Usage: addendum/kcheck6/controls_kcheck6.sh BUILD_DIR   (BUILD_DIR holds the kcheck6 binary)
# (a) (m,a) = (6,7) with all C(17,6) top patterns as leaves must be REJECTED by C4.minors
#     (K_{6,7} has an exact negative value, see ../../README.md section 6, N1).
# (b) every split node of cert_m6_a8.json, turned into a leaf one at a time, must be REJECTED by
#     C4.minors; only the affected top is swept (--part T/18564), so each run is short.
# (v) positive validation: kcheck6 on the four order-5 certificates must print VERIFIED.
# (c) structural corruptions of cert_m6_a8.json: last top removed, first two tops swapped,
#     extra code in tree[0]; REJECTED by C1.tops, C1.tops, C2.tree.
set -u
cd "$(dirname "$0")"
B=${1:-/tmp/kcheck6-build}
K="$B/kcheck6"
C=../../cert_m6_a8.json
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
ulimit -v 4000000
ok=1
expect_reject() { # name expected-check file [options]
    name=$1; want=$2; file=$3; shift 3
    nice "$K" "$@" "$file" > "$T/neg.txt" 2>&1
    rc=$?
    fail=$(grep -m1 '^\[FAIL\]' "$T/neg.txt")
    neg=$(grep -m1 'first negative minor' "$T/neg.txt" | sed 's/^ *//' | cut -c1-160)
    if [ $rc -ne 0 ] && [ "$(tail -1 "$T/neg.txt")" = "REJECTED" ] && [ "${fail#\[FAIL\] $want:}" != "$fail" ]; then
        echo "NEGCTL $name: REJECTED as expected | $fail${neg:+ | $neg}"
    else
        echo "NEGCTL $name: NOT REJECTED AS EXPECTED (exit $rc) | ${fail:-no FAIL line}"
        ok=0
    fi
}
date -u
echo "== (v) validation: kcheck6 on the four order-5 certificates (counts must equal checker-c/README.md)"
O=../../../order5/order-kernel/certifier
for c in m2_a1 m3_a4 m4_a5 m5_a7; do
    opt="--xcheck-stride 1"
    [ "$c" = m5_a7 ] && opt=""
    nice "$K" $opt $O/cert_$c.json > "$T/v.txt" 2>&1
    rc=$?
    echo "   cert_$c (exit $rc): $(grep '^summary' "$T/v.txt" | cut -c1-170) | $(grep -o 'all [0-9]* leaf minors >= 0 exactly (positive [0-9]*, zero [0-9]*; [0-9]* leaves with all minors zero)' "$T/v.txt") | $(tail -1 "$T/v.txt")"
    [ $rc -eq 0 ] && [ "$(tail -1 "$T/v.txt")" = "VERIFIED" ] || ok=0
done
echo "== negative controls"
"$K" --top-only 6 7 "$T/top_only_m6_a7.json" | sed "s|$T|<tmp>|g"
expect_reject "(a) (m,a)=(6,7) top patterns only" C4.minors "$T/top_only_m6_a7.json" --stop-first --identity-stride 1000000
rej=0; acc=0; k=0
while "$K" --mutate leafify:$k $C "$T/lf.json" > "$T/mut.txt" 2>&1; do
    top=$(sed -n 's/.*(top \([0-9]*\),.*/\1/p' "$T/mut.txt")
    desc=$(head -1 "$T/mut.txt" | cut -c1-120)
    nice "$K" --stop-first --identity-stride 1000000 --part $top/18564 "$T/lf.json" > "$T/lf.txt" 2>&1
    if [ $? -ne 0 ] && grep -q '^\[FAIL\] C4.minors' "$T/lf.txt"; then
        rej=$((rej + 1)); echo "   leafify:$k REJECTED by C4.minors | $desc"
    else
        acc=$((acc + 1)); echo "   leafify:$k NOT REJECTED | $desc | $(tail -1 "$T/lf.txt")"; ok=0
    fi
    k=$((k + 1))
done
echo "SWEEP cert_m6_a8: $k split nodes; leafified copies rejected by C4.minors: $rej; not rejected: $acc"
"$K" --mutate droptop $C "$T/d1.json" > /dev/null; expect_reject "(c1) last top removed" C1.tops "$T/d1.json"
"$K" --mutate swaptops $C "$T/d2.json" > /dev/null; expect_reject "(c2) first two tops swapped" C1.tops "$T/d2.json"
"$K" --mutate extracode $C "$T/d3.json" > /dev/null; expect_reject "(c3) extra code in tree[0]" C2.tree "$T/d3.json"
date -u
if [ $ok -eq 1 ]; then echo "CONTROLS: all rejected as expected"; exit 0; else echo "CONTROLS: FAILURE"; exit 1; fi
