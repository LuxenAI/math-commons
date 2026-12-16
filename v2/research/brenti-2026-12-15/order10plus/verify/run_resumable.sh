#!/bin/bash
# Resumable driver: one chain per process, one log per chain under logs/.
# A chain is skipped when its log is complete (contains a final VERIFIED / NOT VERIFIED line)
# and was produced by the current verify.py (sha256 on the first line of the log).
# Usage: bash run_resumable.sh R [R ...]      (R in 10 11 12 13 14)
# Run at most two of these at once (the machine is shared).
cd "$(dirname "$0")" || exit 2
mkdir -p logs
SHA=$(sha256sum verify.py | cut -d' ' -f1)
for r in "$@"; do
  log="logs/verify_r$r.txt"
  if [ -s "$log" ] && head -1 "$log" | grep -q "$SHA" && grep -qxE 'VERIFIED|NOT VERIFIED' "$log"; then
    echo "r=$r: complete log for verify.py $SHA present, skipped"
    continue
  fi
  echo "r=$r: start $(date -u +%FT%TZ)"
  { time nice -n 10 python3 -I -B verify.py --chains "$r" --jobs 1 --secondary; echo "exit=$?"; } > "$log.part" 2>&1
  mv "$log.part" "$log"
  echo "r=$r: done $(date -u +%FT%TZ): $(grep -xE 'VERIFIED|NOT VERIFIED' "$log")"
done
