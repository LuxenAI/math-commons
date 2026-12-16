#!/bin/sh
# Referee's reproduction commands (run from this directory, order7plus/referee).
# At most two CPU-bound processes at a time; heavy steps under nice and ulimit -v 4000000.
set -e
ulimit -v 4000000
# 0. blind verifier, byte-identical copy (sha256 checked against ../verify), run here so that its
#    temporary work directory is created under referee/ (certs and SHA256SUMS are symlinks to ..)
(cd rerun/verify && nice -n 10 python3 -I -B verify.py --jobs 1 > ../verify_rerun.log 2>&1)
# 1-6. own checks
cd own
gcc -O2 -o tp_window tp_window.c -lgmp
gcc -O2 -o hcensus hcensus.c -lgmp
nice -n 10 python3 -I -B selftest_s2.py           > logs/selftest_s2.log
for r in 7 8 9; do nice -n 10 ./tp_window $r; done > logs/tp_window.log
for r in 1 2 3 4 5 6; do nice -n 10 ./tp_window $r 16; done > logs/tp_window_lower_orders.log
nice -n 10 python3 -I -B own_ect.py               > logs/own_ect.log
nice -n 10 python3 -I -B own_census.py --control  > logs/own_census_control.log
(nice -n 10 python3 -I -B own_census.py 7,11; nice -n 10 python3 -I -B own_census.py 8,13
 nice -n 10 python3 -I -B own_census.py 9,15 --skip 9,3)            > logs/own_census_all_but_top9.log
nice -n 10 python3 -I -B own_census.py 9,15 --only 9,3 --part 0/2   > logs/own_census_top9_part0.log
nice -n 10 python3 -I -B own_census.py 9,15 --only 9,3 --part 1/2   > logs/own_census_top9_part1.log
nice -n 10 python3 -I -B own_kernel_sample.py     > logs/own_kernel_sample.log
nice -n 10 python3 -I -B own_G_check.py           > logs/own_G_check.log
python3 -I -B combine_logs.py                     > logs/own_census_summary.log
# also: the addendum's own script, run from order7plus/ with output here
(cd ../.. && nice -n 10 python3 -I -B addendum/assembly_checks.py) > ../rerun/assembly_checks_rerun.log
