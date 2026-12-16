#!/bin/sh
# Certify the finite inputs of GLUING-AE Theorem 7.3 for one chain (r, theta):
#   threshold search, (A_mu) ECT certificate + second route, (C_ae) gate + independent replay, S2 (+ S1 cross-check).
# Usage (from this directory): sh run_chain.sh r theta [REPLAY_DET [REPLAY_FLAG]]
#   REPLAY_DET = bareiss (default) | flint;  REPLAY_FLAG = --primary-only (skip the secondary sanity points)
# One process at a time, nice, 4 GB address-space limit.  Timings go to the logs only.
set -e
cd "$(dirname "$0")"
ulimit -v 4000000
r=$1; th=$2; det=${3:-bareiss}; rflag=${4:-}
P="nice -n 10 python3 -I -B"
step() {
  name=$1; shift
  s=$(date +%s)
  "$@" > logs/$name.log 2>&1
  e=$(date +%s)
  echo "[wall time $((e - s)) s]" >> logs/$name.log
}
step threshold_r$r          $P threshold.py $r
step ect_r${r}_t$th         $P chain_ect.py $r $th
step verify_ect_r${r}_t$th  $P verify_ect.py certs/ect_r${r}_t$th.json
step cae_r${r}_t$th         $P cae.py $r $th
step cae_replay_r${r}_t$th  $P cae_replay.py certs/cae_r${r}_t$th.json --det $det $rflag
step s1s2_r${r}_t$th        $P s1s2.py $r $th
