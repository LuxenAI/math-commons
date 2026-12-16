#!/bin/bash
# Referee rerun of the blind verifier, writing to referee/logs (never to verify/logs, whose files are pinned).
# Lane A: r=14. Lane B: r=10..13. Same per-chain command as run_resumable.sh.
cd /home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/verify || exit 2
OUT=../referee/logs
lane() {
  for r in "$@"; do
    { echo "verify.py sha256 $(sha256sum verify.py | cut -d' ' -f1)"; echo "start $(date -u +%FT%TZ)";
      time nice -n 10 python3 -I -B verify.py --chains "$r" --jobs 1 --secondary; echo "exit=$?"; echo "end $(date -u +%FT%TZ)"; } > "$OUT/verify_r$r.txt" 2>&1
  done
}
lane "$@"
