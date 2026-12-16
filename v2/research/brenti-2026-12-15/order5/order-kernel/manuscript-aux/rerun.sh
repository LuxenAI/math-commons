#!/bin/bash
# Re-run every checker that MANUSCRIPT.md relies on, plus a determinism check of the generator.
# Run from anywhere:  order-kernel/manuscript-aux/rerun.sh > order-kernel/manuscript-aux/rerun_out.txt 2>&1
# Shared-machine rules: nice, ulimit -v 4000000, at most 2 processes at once. About 8 minutes.
# Writes only to a temporary directory and stdout. Nothing under certifier/, checker/, checker-c/
# or referee/ is modified (check.py, verify.py and the referee scripts run with python3 -B; the C
# checker and the generator are copied to the temporary directory and run there).
set -u
cd "$(dirname "$0")/.."
OK=$(pwd)
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
ulimit -v 4000000
fail=0
# t CMD...        : run CMD (output to stdout), then print exit code and wall time
# tf FILE CMD...  : run CMD with its output in FILE, then print exit code and wall time
t()  { local s=$(date +%s.%N); "$@"; local rc=$?; [ $rc -ne 0 ] && fail=1; echo "    exit=$rc wall $(echo "$(date +%s.%N) - $s" | bc) s"; }
tf() { local f=$1; shift; local s=$(date +%s.%N); "$@" > "$f" 2>&1; local rc=$?; [ $rc -ne 0 ] && fail=1; echo "    exit=$rc wall $(echo "$(date +%s.%N) - $s" | bc) s"; }
date -u; python3 --version; gcc --version | head -1
echo "== sha256 of the four certificates"
sha256sum certifier/cert_m2_a1.json certifier/cert_m3_a4.json certifier/cert_m4_a5.json certifier/cert_m5_a7.json
echo "== [1] certifier/check.py"
for c in m2_a1 m3_a4 m4_a5; do echo "-- python3 -B certifier/check.py certifier/cert_$c.json"; t nice python3 -B certifier/check.py certifier/cert_$c.json; done
echo "-- python3 -B certifier/check.py certifier/cert_m5_a7.json --part 0/2 and --part 1/2 (2 processes)"
s=$(date +%s.%N)
nice python3 -B certifier/check.py certifier/cert_m5_a7.json --part 0/2 > "$TMP/p0.txt" 2>&1 & p0=$!
nice python3 -B certifier/check.py certifier/cert_m5_a7.json --part 1/2 > "$TMP/p1.txt" 2>&1 & p1=$!
wait $p0; r0=$?; wait $p1; r1=$?; [ $r0 -ne 0 -o $r1 -ne 0 ] && fail=1
cat "$TMP/p0.txt" "$TMP/p1.txt"; echo "    exit=$r0,$r1 wall $(echo "$(date +%s.%N) - $s" | bc) s"
echo "== [2] certifier/strict_check.py (S1, S2, T1, T2)"
t nice python3 -B certifier/strict_check.py
echo "== [3] checker/verify.py (2 worker processes)"
tf "$TMP/verify.txt" nice python3 -I -B checker/verify.py
grep -E "^(PASS C8|PASS C9e|per-case|VERIFIED)" "$TMP/verify.txt"
echo "== [4] checker-c: kcheck.c built in a temporary copy; certificates read from certifier/"
mkdir -p "$TMP/ok/checker-c"
cp checker-c/kcheck.c checker-c/build.sh checker-c/run_all.sh checker-c/full_xcheck_m5.sh "$TMP/ok/checker-c/"
ln -s "$OK/certifier" "$TMP/ok/certifier"
tf "$TMP/cc.txt" "$TMP/ok/checker-c/run_all.sh"
grep -E "^(summary|VERIFIED|NEGCTL|SWEEP|RUN_ALL)" "$TMP/cc.txt"
echo "== [5] referee exact checks of the representation R1"
t nice python3 -B referee/ref_identity.py
t nice python3 -B referee/ref_identity5.py
echo "== [6] manuscript-aux/aux_checks.py"
tf "$TMP/aux.txt" nice python3 -B manuscript-aux/aux_checks.py
grep -E "^(D4 ok|S1 ok|S2 ok|W ok|T[123] ok|ALL AUX)" "$TMP/aux.txt"
echo "== [7] generator determinism: regenerate in a temporary copy, compare with certifier/ except stats.time"
mkdir -p "$TMP/regen"; cp certifier/gen.py certifier/bbcore.py "$TMP/regen/"
pushd "$TMP/regen" > /dev/null
for ma in "2 1" "3 4" "4 5" "5 7"; do set -- $ma; echo "-- gen.py $1 $2"; tf "$TMP/gen_$1_$2.txt" nice python3 -B gen.py $1 $2; done
sha256sum cert_m*_a*.json
popd > /dev/null
python3 -B - "$OK/certifier" "$TMP/regen" <<'PY' || fail=1
import json, sys
a_dir, b_dir = sys.argv[1], sys.argv[2]
ok = True
for f in ['cert_m2_a1.json', 'cert_m3_a4.json', 'cert_m4_a5.json', 'cert_m5_a7.json']:
    ra, rb = open(a_dir + '/' + f).read(), open(b_dir + '/' + f).read()
    a, b = json.loads(ra), json.loads(rb)
    ta, tb = a['stats'].pop('time'), b['stats'].pop('time')
    same = (a == b) and ra.replace(repr(ta), 'T') == rb.replace(repr(tb), 'T')
    ok &= same
    print('%s: identical except stats.time: %s (stored %.3f s, regenerated %.3f s)' % (f, same, ta, tb))
sys.exit(0 if ok else 1)
PY
date -u
[ $fail -eq 0 ] && echo "RERUN: ALL PASSED" || echo "RERUN: FAILURE"
