#!/bin/sh
# Optional, slower run (about 15-20 minutes): every one of the ~2e8 leaf minors of cert_m5_a7 is
# computed twice, by the 256-bit wedge recursion and by GMP Bareiss elimination, and the two must
# agree; and the leaf identity K(s) = sum_J det[b_J] prod_g det[B(t)] is checked exactly at two
# points of every leaf. Writes full_xcheck_m5_out.txt next to this script.
cd "$(dirname "$0")"
ulimit -v 4000000
{ date -u; nice ./kcheck --xcheck-stride 1 --identity-stride 1 ../certifier/cert_m5_a7.json; echo "exit=$?"; date -u; } > full_xcheck_m5_out.txt 2>&1
