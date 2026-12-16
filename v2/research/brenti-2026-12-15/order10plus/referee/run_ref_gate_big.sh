#!/bin/bash
# Full own replay of the gate for r = 13 and r = 14 (every cell, digests compared); one process.
cd "$(dirname "$0")" || exit 2
for rt in "13 24" "14 26"; do
  set -- $rt
  { echo "# ref_gate.py ../certs $1 $2 --fraction-sample 16 ; start $(date -u +%FT%TZ)"; sha256sum ref_gate.py;
    time nice -n 10 python3 -I -B ref_gate.py ../certs $1 $2 --fraction-sample 16; echo "exit=$?"; } > logs/ref_gate_r$1.log 2>&1
done
echo done
