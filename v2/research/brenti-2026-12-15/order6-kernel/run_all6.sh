#!/bin/bash
# Full reproduction for the order-6 kernel certificate (m=6, a0=8).
# Shared-machine rules: nice, ulimit -v 4000000, at most 2 processes at once.
set -e
cd "$(dirname "$0")"
ulimit -v 4000000
T() { local s=$(date +%s.%N); "$@"; echo "    wall $(echo "$(date +%s.%N) - $s" | bc) s"; }
echo "== environment"; gcc --version | head -1; python3 --version; python3 -c "import numpy; print('numpy', numpy.__version__)"
echo "== build"
gcc -O3 -march=native -fno-fast-math -Wall -shared -fPIC -o libminors.so minors.c
gcc -O3 -march=native -fno-fast-math -Wall -shared -fPIC -o libcheck6.so check6.c
echo "== kernel tests (exact comparison with Python integer determinants)"
T nice python3 test_kernel.py | tail -n 3
echo "== validation: regenerate the order-5 certificates' trees with the C generator"
O=../order5/order-kernel/certifier
mkdir -p parts
for ma in "2 1" "3 4" "4 5" "5 7"; do
  set -- $ma
  nice python3 gen6.py $1 $2 --quiet --out parts/val_m$1_a$2.json | grep STATS
  python3 merge6.py parts/val_merged_m$1_a$2.json parts/val_m$1_a$2.json > /dev/null
  python3 -c "
import json; a=json.load(open('parts/val_merged_m$1_a$2.json')); b=json.load(open('$O/cert_m$1_a$2.json'))
assert a['tops']==b['tops'] and a['tree']==b['tree']; print('   (m,a)=($1,$2): tree identical to $O/cert_m$1_a$2.json')"
  rm -f parts/val_m$1_a$2.json parts/val_merged_m$1_a$2.json
  nice python3 check6.py $O/cert_m$1_a$2.json
done
echo "== generate (6,8): 2 parts in parallel"
s=$(date +%s.%N)
nice python3 gen6.py 6 8 --part 0/2 --maxdepth 30 --out parts/part_m6_a8_0of2.json > logs/gen_m6_a8_part0.txt 2>&1 &
p0=$!
nice python3 gen6.py 6 8 --part 1/2 --maxdepth 30 --out parts/part_m6_a8_1of2.json > logs/gen_m6_a8_part1.txt 2>&1 &
p1=$!
wait $p0; wait $p1
tail -n 2 logs/gen_m6_a8_part0.txt logs/gen_m6_a8_part1.txt | cut -c1-200
echo "    wall $(echo "$(date +%s.%N) - $s" | bc) s"
python3 merge6.py cert_m6_a8.json parts/part_m6_a8_0of2.json parts/part_m6_a8_1of2.json | cut -c1-200
sha256sum cert_m6_a8.json
sha256sum -c cert_m6_a8.json.sha256
echo "== independent check (6,8): 2 parts in parallel"
s=$(date +%s.%N)
nice python3 check6.py cert_m6_a8.json --part 0/2 > logs/check6_m6_a8_part0.txt 2>&1 &
p0=$!
nice python3 check6.py cert_m6_a8.json --part 1/2 > logs/check6_m6_a8_part1.txt 2>&1 &
p1=$!
wait $p0; wait $p1
cat logs/check6_m6_a8_part0.txt logs/check6_m6_a8_part1.txt
echo "    wall $(echo "$(date +%s.%N) - $s" | bc) s"
echo "== strictness S1, S2 (and sanity T1, T2)"
T nice python3 strict_check6.py | grep -v 'S2 needed'
echo "== controls"
T nice python3 controls6.py
echo "== sha256"
sha256sum cert_m6_a8.json bern.py gen6.py merge6.py minors.c check6.py check6.c strict_check6.py kexact.py controls6.py test_kernel.py
