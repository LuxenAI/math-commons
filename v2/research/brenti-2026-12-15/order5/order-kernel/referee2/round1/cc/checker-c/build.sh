#!/bin/sh
# Build the C checker. Requires gcc and GMP (Debian/Ubuntu: apt-get install -y libgmp-dev).
set -e
cd "$(dirname "$0")"
gcc -O2 -std=gnu11 -Wall -Wextra -o kcheck.tmp kcheck.c -lgmp
mv -f kcheck.tmp kcheck
echo "built checker-c/kcheck"
