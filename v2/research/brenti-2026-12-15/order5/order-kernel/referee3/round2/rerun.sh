#!/bin/bash
# referee3 round 2 re-runs. Run from order-kernel/: bash referee3/round2/rerun.sh
# At most 2 processes at once; nice; 4 GB virtual memory limit. Writes only into referee3/round2/
# and into a scratch copy of checker-c given as $1.
set -u
ulimit -v 4000000
OUT=referee3/round2
SCR=$1
t() { local s=$(date +%s); "$@"; local rc=$?; echo "[exit $rc, $(( $(date +%s)-s )) s]"; }
echo "start $(date -u)"
( t nice python3 -I -B supplement/l4_proof_checks.py ) > $OUT/l4_proof_checks_rerun.txt 2>&1
( t nice python3 -I -B checker/verify.py ) > $OUT/verify_rerun.txt 2>&1
( for c in m2_a1 m3_a4 m4_a5; do t nice python3 -I -B certifier/check.py certifier/cert_$c.json; done ) > $OUT/check_small_rerun.txt 2>&1
( t nice python3 -I -B certifier/check.py certifier/cert_m5_a7.json --part 0/2 ) > $OUT/check_m5_p0_rerun.txt 2>&1 &
( t nice python3 -I -B certifier/check.py certifier/cert_m5_a7.json --part 1/2 ) > $OUT/check_m5_p1_rerun.txt 2>&1 &
wait
( t nice python3 -I -B certifier/strict_check.py ) > $OUT/strict_check_rerun.txt 2>&1
( t nice python3 -I -B manuscript-aux/aux_checks.py ) > $OUT/aux_checks_rerun.txt 2>&1
( t bash $SCR/checker-c/run_all.sh ) > $OUT/checkerc_run_all_rerun.txt 2>&1
( t nice python3 -B referee/ref_identity.py ) > $OUT/ref_identity_rerun.txt 2>&1
( t nice python3 -B referee/ref_identity5.py ) > $OUT/ref_identity5_rerun.txt 2>&1
echo "end $(date -u)"
