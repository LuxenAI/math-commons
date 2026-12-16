#!/bin/bash
# Referee's own checks, one process at a time, logs under referee/logs/.
cd "$(dirname "$0")" || exit 2
C=../certs
run() { name=$1; shift; { echo "# $* ; start $(date -u +%FT%TZ)"; sha256sum "$1" 2>/dev/null; time nice -n 10 python3 -B "$@"; echo "exit=$?"; } > logs/$name.log 2>&1; }
run ref_s1s2 ref_s1s2.py $C
run ref_threshold ref_threshold.py $C
run ref_ect_controls ref_ect_controls.py
run ref_ect_r14 ref_ect.py $C 14 26 --value-samples 2
run ref_ect_r11 ref_ect.py $C 11 19 --value-samples 1
run ref_ect_r10 ref_ect.py $C 10 17 --value-samples 1
run ref_ect_r12 ref_ect.py $C 12 22 --value-samples 1
run ref_ect_r13 ref_ect.py $C 13 24 --value-samples 1
run ref_misc ref_misc.py
for r in 10 11 12; do t=$(python3 -I -B -c "print({10:17,11:19,12:22}[$r])"); run ref_gate_r$r ref_gate.py $C $r $t --fraction-sample 20; done
echo done
