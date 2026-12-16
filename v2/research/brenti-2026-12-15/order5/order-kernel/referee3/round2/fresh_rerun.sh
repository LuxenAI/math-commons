#!/bin/bash
# Fresh referee re-run of every verifier cited by MANUSCRIPT.md sha256 ad652fdc...
# Run from order-kernel/:  referee3/round2/fresh_rerun.sh > referee3/round2/fresh_rerun_out.txt 2>&1
# nice, ulimit -v 4000000, at most 2 processes at once. Writes only to stdout and a scratch dir.
set -u
cd "$(dirname "$0")/../.."
OK=$(pwd)
TMP=$(mktemp -d -p "${SCRATCH:-/tmp}"); trap 'rm -rf "$TMP"' EXIT
ulimit -v 4000000
fail=0
t() { local s=$(date +%s.%N); "$@"; local rc=$?; [ $rc -ne 0 ] && fail=1; echo "    exit=$rc wall $(echo "$(date +%s.%N) - $s" | bc) s"; }
date -u; python3 --version; gcc --version | head -1
echo "== manuscript sha256 before"; sha256sum MANUSCRIPT.md supplement/L4-PROOF.md
echo "== [1] checker/verify.py, run in its directory (2 workers)"
pushd checker >/dev/null; t nice python3 -I -B verify.py > "$TMP/verify.txt" 2>&1; popd >/dev/null; tail -40 "$TMP/verify.txt"
grep -q '^VERIFIED' "$TMP/verify.txt" || fail=1
echo "== [2] certifier/check.py small certificates"
for c in m2_a1 m3_a4 m4_a5; do t nice python3 -I -B certifier/check.py certifier/cert_$c.json; done
echo "== [3] certifier/check.py (5,7) two halves in parallel"
s=$(date +%s.%N)
nice python3 -I -B certifier/check.py certifier/cert_m5_a7.json --part 0/2 > "$TMP/p0.txt" 2>&1 & p0=$!
nice python3 -I -B certifier/check.py certifier/cert_m5_a7.json --part 1/2 > "$TMP/p1.txt" 2>&1 & p1=$!
wait $p0; r0=$?; wait $p1; r1=$?; [ $r0 -ne 0 -o $r1 -ne 0 ] && fail=1
cat "$TMP/p0.txt" "$TMP/p1.txt"; echo "    exit=$r0,$r1 wall $(echo "$(date +%s.%N) - $s" | bc) s"
echo "== [4] checker-c/run_all.sh in a scratch copy, certificates read in place via symlink"
mkdir -p "$TMP/ok/checker-c"
cp checker-c/kcheck.c checker-c/build.sh checker-c/run_all.sh checker-c/full_xcheck_m5.sh "$TMP/ok/checker-c/"
ln -s "$OK/certifier" "$TMP/ok/certifier"
t "$TMP/ok/checker-c/run_all.sh" > "$TMP/cc.txt" 2>&1; grep -v '^\s*$' "$TMP/cc.txt" | tail -60
grep -q 'RUN_ALL' "$TMP/cc.txt" || true
echo "== [5] certifier/strict_check.py"
t nice python3 -I -B certifier/strict_check.py > "$TMP/sc.txt" 2>&1; tail -25 "$TMP/sc.txt"
echo "== [6] manuscript-aux/aux_checks.py"
t nice python3 -I -B manuscript-aux/aux_checks.py > "$TMP/aux.txt" 2>&1; tail -40 "$TMP/aux.txt"
echo "== [7] referee/ref_identity.py and ref_identity5.py"
t nice python3 -I -B referee/ref_identity.py > "$TMP/ri.txt" 2>&1; tail -25 "$TMP/ri.txt"
t nice python3 -I -B referee/ref_identity5.py > "$TMP/ri5.txt" 2>&1; tail -12 "$TMP/ri5.txt"
echo "== [8] supplement/l4_proof_checks.py"
t nice python3 -I -B supplement/l4_proof_checks.py > "$TMP/l4.txt" 2>&1; tail -30 "$TMP/l4.txt"
echo "== manuscript sha256 after"; sha256sum MANUSCRIPT.md supplement/L4-PROOF.md
date -u
[ $fail -eq 0 ] && echo "FRESH RERUN: ALL PASSED" || echo "FRESH RERUN: FAILURE (see above)"
