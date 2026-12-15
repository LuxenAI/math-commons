#!/bin/bash
# Reproduce everything: generate the four certificates, check them, run the strictness checks.
# Respects the shared-machine rules: nice, ulimit -v 4000000, at most 2 processes at once.
set -e
cd "$(dirname "$0")"
ulimit -v 4000000
t() { local s=$(date +%s.%N); "$@"; echo "    wall $(echo "$(date +%s.%N) - $s" | bc) s"; }
echo "== generate"
for ma in "2 1" "3 4" "4 5" "5 7"; do
  set -- $ma
  echo "-- gen m=$1 a=$2"; t nice python3 gen.py $1 $2 > log_gen_m$1_a$2.txt 2>&1; tail -1 log_gen_m$1_a$2.txt
done
echo "== check"
for f in cert_m2_a1.json cert_m3_a4.json cert_m4_a5.json; do
  echo "-- check $f"; t nice python3 check.py $f
done
echo "-- check cert_m5_a7.json (2 parts in parallel)"
s=$(date +%s.%N)
nice python3 check.py cert_m5_a7.json --part 0/2 > chk57_p0.txt 2>&1 &
p0=$!
nice python3 check.py cert_m5_a7.json --part 1/2 > chk57_p1.txt 2>&1 &
p1=$!
wait $p0; wait $p1
cat chk57_p0.txt chk57_p1.txt
echo "    wall $(echo "$(date +%s.%N) - $s" | bc) s"
echo "== strictness and finite range"
t nice python3 strict_check.py
echo "== sha256"
sha256sum cert_m*_a*.json check.py strict_check.py gen.py bbcore.py
