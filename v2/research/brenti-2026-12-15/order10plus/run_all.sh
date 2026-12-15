#!/bin/sh
# Full reproduction of order10plus/ (sh run_all.sh, from any directory).
# Shared machine: nice, 4 GB address-space limit, one process at a time (the runs recorded in logs/ used at
# most two at a time).  Approximate single-core wall times on the machine used (see logs/ and README.md section 5):
#   r = 7..10 together ~1.5 min; r = 11 ~3 min; r = 12 ~13 min; r = 13 ~45 min; r = 14 ~1.5 h (replay with the
#   flint determinant; the Bareiss replay at r = 14 was estimated at > 2 h and not run); controls, cross-checks,
#   summary ~1 min.
set -e
cd "$(dirname "$0")"
ulimit -v 4000000
P="nice -n 10 python3 -I -B"
step() {
  name=$1; shift
  s=$(date +%s)
  "$@" > logs/$name.log 2>&1
  e=$(date +%s)
  echo "[wall time $((e - s)) s]" >> logs/$name.log
}

# r = 10: second route on the order7plus (10,17) ECT certificate (the task's prescribed reuse)
step r10_check_chain_ect_order7plus_cert $P ../order7plus/check_chain.py ../order7plus/certs/chain_m10_a17_leafc.json --ect-only

# validation chains (r = 7, 8, 9 with theta = 11, 13, 15) and orders 10..13: full pipeline per chain
for t in "7 11" "8 13" "9 15" "10 17" "11 19" "12 22" "13 24"; do
  set -- $t
  sh run_chain.sh $1 $2
done
# order 14: same pipeline; the gate replay uses flint fmpz_mat.det on its independently computed integer matrix
sh run_chain.sh 14 26 flint

# negative controls, cross-checks against order7plus and GLUING-AE, summary
step controls   $P controls.py
step crosscheck $P crosscheck.py
step summarize  $P summarize.py 7:11 8:13 9:15 10:17 11:19 12:22 13:24 14:26

sha256sum $(ls *.py *.sh README.md certs/*.json logs/*.log | sort) > SHA256SUMS
