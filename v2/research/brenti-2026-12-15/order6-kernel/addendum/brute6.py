#!/usr/bin/env python3
"""Brute-force sanity check (not a proof step): every minor of order 1..6 of the truncation
(E(a,b))_{0<=a,b<=N} is > 0 if admissible (b_s <= a_s for all s) and = 0 otherwise.
Exact integer (fraction-free Bareiss) determinants, standard library only.
This is the order-6 analogue of claim C10 of the order-5 run (which used N = 13 and orders 2..5).
Usage: python3 brute6.py [N]   (default N = 13)
"""
import sys, time
from itertools import combinations

N = int(sys.argv[1]) if len(sys.argv) > 1 else 13
T0 = time.time()
E = [[0] * (N + 1) for _ in range(N + 1)]
E[0][0] = 1
for n in range(1, N + 1):
    for k in range(n + 1):
        E[n][k] = (k + 1) * E[n - 1][k] + ((n - k + 1) * E[n - 1][k - 1] if k >= 1 else 0)


def bareiss(A):
    n, sign, prev = len(A), 1, 1
    for i in range(n - 1):
        if A[i][i] == 0:
            sw = next((r for r in range(i + 1, n) if A[r][i] != 0), None)
            if sw is None:
                return 0
            A[i], A[sw] = A[sw], A[i]
            sign = -sign
        Ai = A[i]
        p = Ai[i]
        for r in range(i + 1, n):
            Ar = A[r]
            q = Ar[i]
            for c in range(i + 1, n):
                Ar[c] = (Ar[c] * p - q * Ai[c]) // prev
        prev = p
    return sign * A[n - 1][n - 1]


tot = 0
for m in range(1, 7):
    sets = list(combinations(range(N + 1), m))
    npos = nzero = 0
    for al in sets:
        rows = [E[a] for a in al]
        for be in sets:
            d = bareiss([[r[b] for b in be] for r in rows])
            adm = all(b <= a for a, b in zip(al, be))
            if adm:
                assert d > 0, ('admissible minor not positive', al, be, d)
                npos += 1
            else:
                assert d == 0, ('inadmissible minor nonzero', al, be, d)
                nzero += 1
    tot += npos + nzero
    print('[OK] order %d, indices 0..%d: %d admissible minors > 0, %d inadmissible minors = 0'
          % (m, N, npos, nzero), flush=True)
print('ALL %d MINORS OF ORDER <= 6 OF THE TRUNCATION 0..%d: > 0 IFF ADMISSIBLE  wall %.1f s'
      % (tot, N, time.time() - T0))
