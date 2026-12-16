#!/bin/bash
# Build kcheck6 (derived from order5/order-kernel/checker-c/kcheck.c by make_kcheck6.py) and run it on
# cert_m6_a8.json in two parts in parallel.  Shared-machine rules: nice, ulimit -v 4000000, 2 processes.
# Usage: addendum/kcheck6/run_kcheck6.sh BUILD_DIR   (BUILD_DIR receives the binary; logs go to addendum/logs)
set -e
cd "$(dirname "$0")"
B=${1:-/tmp/kcheck6-build}
mkdir -p "$B"
python3 make_kcheck6.py ../../../order5/order-kernel/checker-c/kcheck.c kcheck6.c
gcc -O2 -std=gnu11 -Wall -Wextra -o "$B/kcheck6" kcheck6.c -lgmp
ulimit -v 4000000
for P in 0 1; do
  { date -u; nice "$B/kcheck6" --part $P/2 --identity-stride 499 ../../cert_m6_a8.json; echo "exit=$?"; date -u; } \
    > ../logs/kcheck6_m6_a8_part$P.txt 2>&1 &
done
wait
tail -n 4 ../logs/kcheck6_m6_a8_part0.txt ../logs/kcheck6_m6_a8_part1.txt
