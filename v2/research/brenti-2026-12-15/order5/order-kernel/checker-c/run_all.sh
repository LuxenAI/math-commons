#!/bin/bash
# Full reproduction for checker-c: build, check the four certificates, run the negative controls.
# Usage (from anywhere):  checker-c/run_all.sh > checker-c/run_all_out.txt 2>&1
# Runs one process at a time under nice with a 4 GB virtual-memory limit; about 5 minutes.
set -u
cd "$(dirname "$0")"
ulimit -v 4000000
CERT=../certifier
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
ok=1
# corrupted copies live in a temporary directory; print it as <tmp> in the log
mk() { ./kcheck "$@" | sed "s|$TMP|<tmp>|g"; }

echo "== environment"
date -u
gcc --version | head -1
printf 'GMP %s\n' "$(grep -m1 '__GNU_MP_VERSION ' /usr/include/x86_64-linux-gnu/gmp.h 2>/dev/null | awk '{print $3}').$(grep -m1 '__GNU_MP_VERSION_MINOR' /usr/include/x86_64-linux-gnu/gmp.h 2>/dev/null | awk '{print $3}')"
echo "== build"
nice ./build.sh || exit 1
echo "== sha256 of inputs and sources"
sha256sum kcheck.c build.sh run_all.sh full_xcheck_m5.sh $CERT/cert_m2_a1.json $CERT/cert_m3_a4.json $CERT/cert_m4_a5.json $CERT/cert_m5_a7.json

echo "== positive runs (each must end with VERIFIED and exit 0)"
for c in m2_a1 m3_a4 m4_a5 m5_a7; do
    opt="--xcheck-stride 1"
    [ "$c" = m5_a7 ] && opt=""
    echo "-- ./kcheck $opt $CERT/cert_$c.json"
    nice ./kcheck $opt $CERT/cert_$c.json > "$TMP/out_$c.txt" 2>&1
    rc=$?
    cat "$TMP/out_$c.txt"
    if [ $rc -ne 0 ] || [ "$(tail -1 "$TMP/out_$c.txt")" != "VERIFIED" ]; then
        echo "POSITIVE RUN FAILED: cert_$c (exit $rc)"
        ok=0
    fi
done

# expect_reject NAME EXPECTED_CHECK FILE [options]: kcheck must exit nonzero, print REJECTED, and the
# first [FAIL] line must be the expected check (so the rejection has the intended cause).
expect_reject() {
    name=$1; want=$2; file=$3; shift 3
    nice ./kcheck "$@" "$file" > "$TMP/neg.txt" 2>&1
    rc=$?
    fail=$(grep -m1 '^\[FAIL\]' "$TMP/neg.txt")
    neg=$(grep -m1 'first negative minor' "$TMP/neg.txt" | sed 's/^ *//')
    if [ $rc -ne 0 ] && [ "$(tail -1 "$TMP/neg.txt")" = "REJECTED" ] && [ "${fail#\[FAIL\] $want:}" != "$fail" ]; then
        echo "NEGCTL $name: REJECTED as expected | $fail${neg:+ | $neg}"
    else
        echo "NEGCTL $name: NOT REJECTED AS EXPECTED (exit $rc) | ${fail:-no FAIL line}"
        ok=0
    fi
}

echo "== negative controls (each must be REJECTED by the stated check)"
mk --top-only 3 3 "$TMP/top_only_m3_a3.json"
expect_reject "(a) (m,a)=(3,3) top patterns only" C4.minors "$TMP/top_only_m3_a3.json"

mk --mutate leafify:0 $CERT/cert_m5_a7.json "$TMP/m5_leafify0.json"
expect_reject "(b) cert_m5_a7, split node 0 turned into a leaf" C4.minors "$TMP/m5_leafify0.json"

mk --mutate overwrite:0 $CERT/cert_m5_a7.json "$TMP/m5_overwrite0.json"
expect_reject "(c) cert_m5_a7, split code 0 overwritten by -1 (subtree left in place)" C2.tree "$TMP/m5_overwrite0.json"

mk --mutate droptop $CERT/cert_m5_a7.json "$TMP/m5_droptop.json"
expect_reject "(d1) cert_m5_a7, last top pattern removed" C1.tops "$TMP/m5_droptop.json"

mk --mutate swaptops $CERT/cert_m5_a7.json "$TMP/m5_swaptops.json"
expect_reject "(d2) cert_m5_a7, first two top patterns swapped" C1.tops "$TMP/m5_swaptops.json"

mk --mutate extracode $CERT/cert_m5_a7.json "$TMP/m5_extracode.json"
expect_reject "(e) cert_m5_a7, extra code appended to tree[0]" C2.tree "$TMP/m5_extracode.json"

echo "== supplementary sweep: every split node of every certificate turned into a leaf"
echo "   (stops at the first negative minor; identity test on leaf 0 only, to save time)"
for c in m3_a4 m4_a5 m5_a7; do
    k=0; rej=0; acc=0
    while ./kcheck --mutate leafify:$k $CERT/cert_$c.json "$TMP/lf.json" > /dev/null 2>&1; do
        nice ./kcheck --stop-first --identity-stride 1000000 "$TMP/lf.json" > "$TMP/lf.txt" 2>&1
        if [ $? -ne 0 ] && grep -q '^\[FAIL\] C4.minors' "$TMP/lf.txt"; then
            rej=$((rej + 1))
        else
            acc=$((acc + 1))
            echo "   cert_$c split node $k: leafified copy NOT rejected ($(tail -1 "$TMP/lf.txt"))"
        fi
        k=$((k + 1))
    done
    echo "SWEEP cert_$c: $k split nodes; leafified copies rejected by C4.minors: $rej; not rejected: $acc"
done

echo "== done"
date -u
if [ $ok -eq 1 ]; then
    echo "RUN_ALL: all four certificates VERIFIED and all negative controls REJECTED"
    exit 0
else
    echo "RUN_ALL: FAILURE"
    exit 1
fi
