#!/bin/sh
# Full reproduction of order10plus/ (sh run_all.sh, from any directory).  Overwrites certs/ and logs/.
# Shared machine: nice, 4 GB address-space limit, one process at a time (the recorded runs used at most two at a
# time).  Approximate single-core wall times on the machine used (logs/ and README.md section 5):
#   r = 7..10 together ~2 min; r = 11 ~3 min; r = 12 ~11 min; r = 13 ~56 min; r = 14 ~1.75 h;
#   controls, cross-checks, sanity, audit, summary ~3 min.  Total ~3 h on one core.
# At the end the certificates and the code are compared with SHA256SUMS (the logs differ in their wall times).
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

# validation chains (r = 7, 8, 9 with theta = 11, 13, 15), then orders 10..13: full pipeline per chain
# (threshold search, ECT certificate, second ECT route, (C_ae) gate with both points, replay, S2/S1)
for t in "7 11" "8 13" "9 15" "10 17" "11 19" "12 22" "13 24"; do
  set -- $t
  sh run_chain.sh $1 $2
done
# r = 10: the order7plus (10,17) ECT certificate re-verified with ../order7plus/check_chain.py (prescribed reuse)
step r10_check_chain_ect_order7plus_cert $P ../order7plus/check_chain.py ../order7plus/certs/chain_m10_a17_leafc.json --ect-only

# order 14: the gate without the secondary sanity points (--no-secondary); its replay (pure-Python Bareiss) in two
# parts balanced by cell count (each part about 35 min)
step threshold_r14                $P threshold.py 14
step ect_r14_t26                  $P chain_ect.py 14 26
step verify_ect_r14_t26           $P verify_ect.py certs/ect_r14_t26.json
step cae_r14_t26                  $P cae.py 14 26 --no-secondary
step cae_replay_r14_t26_part0of2  $P cae_replay.py certs/cae_r14_t26.json --det bareiss --part 0/2
step cae_replay_r14_t26_part1of2  $P cae_replay.py certs/cae_r14_t26.json --det bareiss --part 1/2
step s1s2_r14_t26                 $P s1s2.py 14 26

# negative controls, cross-checks against order7plus and GLUING-AE, sanity samples, certificate audit, summary
CHAINS="7:11 8:13 9:15 10:17 11:19 12:22 13:24 14:26"
step controls      $P controls.py
step crosscheck    $P crosscheck.py
step sanity_minors $P sanity_minors.py 14 300 60 40
step audit_certs   $P audit_certs.py $CHAINS
step summarize     $P summarize.py $CHAINS

# compare the regenerated certificates and the code with the recorded SHA256SUMS (logs excluded: wall times)
grep -v ' logs/' SHA256SUMS | sha256sum -c -
# SHA256SUMS itself was written by:
#   sha256sum $(ls *.py *.sh README.md certs/*.json logs/*.log | sort) > SHA256SUMS
