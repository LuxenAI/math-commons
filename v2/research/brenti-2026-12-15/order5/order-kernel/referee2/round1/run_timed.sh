#!/bin/bash
# usage: run_timed.sh OUTFILE cmd args...   (run from order-kernel/)
out=$1; shift
ulimit -v 4000000
t0=$(date +%s.%N)
{ echo "CMD: $*"; echo "START: $(date -u +%H:%M:%S)"; nice "$@"; rc=$?; t1=$(date +%s.%N); echo "EXIT: $rc"; echo "WALL: $(echo "$t1 - $t0" | bc) s"; } > "$out" 2>&1
