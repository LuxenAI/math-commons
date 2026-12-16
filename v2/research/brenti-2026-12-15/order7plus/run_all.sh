#!/bin/sh
# Reproduce every certificate and log in this directory (run from this directory: sh run_all.sh).
# Shared-machine rules: nice, 4 GB address-space limit, at most two heavy processes at a time.
# Approximate single-core times on the machine used:
#   validation, controls, (7,11), (8,13), checkers, S1/S2: about 15 min in total
#   (9,15): chain with leafc about 22 min, route F about 32 min (run in parallel)
#   (10,17) partial: chain about 14 min; the two N = 6 items about 2 h of CPU in total, split over two
#   processes by cell parity; route F for N <= 5 about 10 min.
set -e
ulimit -v 4000000
gcc -O2 -Wall -o leafc leafc.c -lgmp -lm
P="nice python3 -I -B"

# ---- validation (K >= 0 known): must certify
$P chain.py 5 7  > logs/chain_m5_a7.log 2>&1
$P chain.py 6 8  > logs/chain_m6_a8.log 2>&1
# ---- controls (exact negatives of K or of a Wronskian known): must fail
$P chain.py 6 7  > logs/chain_m6_a7.log 2>&1
$P chain.py 7 10 > logs/chain_m7_a10.log 2>&1
$P chain.py 8 12 > logs/chain_m8_a12.log 2>&1
$P test_controls.py > logs/test_controls.log 2>&1

# ---- targets (7,11), (8,13): Python certifier
$P chain.py 7 11 > logs/chain_m7_a11.log 2>&1
$P chain.py 8 13 > logs/chain_m8_a13.log 2>&1
# independent Python checker
for c in m5_a7 m6_a8 m7_a11 m8_a13; do $P check_chain.py certs/chain_$c.json > logs/check_chain_$c.log 2>&1; done
# leafc routes P and F on the Python-certified chains (validates leafc against the exact Python census)
for t in "5 7" "6 8" "7 11" "8 13"; do
  set -- $t
  $P run_leafc.py $1 $2 P > logs/leafc_m$1_a$2_P.log 2>&1
  $P run_leafc.py $1 $2 F > logs/leafc_m$1_a$2_F.log 2>&1
  $P compare_routes.py $1 $2 > logs/compare_routes_m$1_a$2.log 2>&1
done

# ---- target (9,15): ECT in Python, (C) by leafc route P (certificate) and route F (independent route)
$P chain.py 9 15 --engine leafc > logs/chain_m9_a15_leafc.log 2>&1 &
$P run_leafc.py 9 15 F > logs/leafc_m9_a15_F.log 2>&1
wait
$P check_chain.py certs/chain_m9_a15_leafc.json --ect-only > logs/check_chain_m9_a15_ect.log 2>&1
$P compare_routes.py 9 15 > logs/compare_routes_m9_a15.log 2>&1

# ---- (10,17), partial: every item except the N = 7 item H^(10,17)_2 (about 4.4e12 leaf minors, not attempted)
$P chain.py 10 17 --engine leafc --skip 10,3 --skip 10,4 --skip 9,3 > logs/chain_m10_a17_leafc.log 2>&1
for it in "10 4" "9 3"; do
  set -- $it
  $P run_leafc.py 10 17 P $1,$2 --cells 0/2 > logs/leafc_m10_a17_P_part$1-$2_cells0of2.log 2>&1 &
  $P run_leafc.py 10 17 P $1,$2 --cells 1/2 > logs/leafc_m10_a17_P_part$1-$2_cells1of2.log 2>&1
  wait
  $P merge_cells.py 10 17 P $1 $2 2 > logs/merge_m10_a17_P_part$1-$2.log 2>&1
done
$P run_leafc.py 10 17 F --maxN 5 > logs/leafc_m10_a17_F_Nle5.log 2>&1
$P check_chain.py certs/chain_m10_a17_leafc.json --ect-only > logs/check_chain_m10_a17_ect.log 2>&1
$P compare_routes.py 10 17 --partial > logs/compare_routes_m10_a17.log 2>&1

# ---- S1 / S2 / window, and sanity checks
for t in "7 11" "8 13" "9 15"; do set -- $t; $P strict.py $1 $2 > logs/strict_r$1_t$2.log 2>&1; done
$P sanity_K.py 7:11 8:13 9:15 > logs/sanity_K.log 2>&1

sha256sum $(ls *.py *.c *.sh README.md certs/*.json logs/*.log | sort) > SHA256SUMS
