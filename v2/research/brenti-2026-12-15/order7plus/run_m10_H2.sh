#!/bin/bash
# Resumable census of H^(10,17)_2 (mu=10, n0=3, N=7) by leafc route P, split into K cell-parts
# (index = i mod K); a part whose JSON already exists is skipped. Runs P parts at a time at nice 19.
K=${K:-36}; P=${P:-3}
cd "$(dirname "$0")"
seq 0 $((K-1)) | xargs -P "$P" -I{} sh -c '
  f=certs/leafc_m10_a17_P_part10-3_cells{}of'"$K"'.json
  [ -s "$f" ] && exit 0
  nice -n 19 python3 -I -B run_leafc.py 10 17 P 10,3 --cells {}/'"$K"' > logs/m10_a17_H2/part{}.log 2>&1
'
echo "ALL PARTS DONE" >> logs/m10_a17_H2/driver.log
