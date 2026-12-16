#!/usr/bin/env python3
"""Referee brute force: every minor of order 1..6 of (E(a,b))_{0<=a,b<=N} is > 0 if admissible
(b_s <= a_s for all s) and exactly 0 otherwise.  E from the descent recurrence (cross-checked
against a permutation count for n+1 <= 8).  Minors are built level by level with the Laplace
expansion along the last row: [alpha|beta] = sum_t (-1)^(r+t) E(a_r,b_t) [alpha - a_r | beta - b_t],
so every minor of order r is computed from the stored minors of order r-1 (no elimination).
Usage: python3 ref_brute.py [N]   (default 12)
"""
import os, sys, time
from itertools import combinations
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refspline import E, E_perm

N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
T0 = time.time()
for n in range(8):
    assert E_perm(n) == [E(n, k) for k in range(n + 1)]
Em = [[E(a, b) for b in range(N + 1)] for a in range(N + 1)]
idx = range(N + 1)
prev = {(): {(): 1}}            # order 0
total = 0
for r in range(1, 7):
    subsets = list(combinations(idx, r))
    cur = {} if r < 6 else None
    npos = nzero = 0
    for al in subsets:
        a_last = al[-1]
        rowE = Em[a_last]
        P = prev[al[:-1]]
        row = {}
        for be in subsets:
            s = 0
            for t in range(r):
                e = rowE[be[t]]
                if e:
                    sub = P[be[:t] + be[t + 1:]]
                    if sub:
                        s += e * sub if (r - 1 - t) % 2 == 0 else -e * sub
            adm = all(b <= a for a, b in zip(al, be))
            if adm:
                assert s > 0, ('admissible minor not > 0', al, be, s)
                npos += 1
            else:
                assert s == 0, ('inadmissible minor != 0', al, be, s)
                nzero += 1
            if cur is not None:
                row[be] = s
        if cur is not None:
            cur[al] = row
    total += npos + nzero
    print('[OK] order %d, indices 0..%d: %d admissible > 0, %d inadmissible = 0' % (r, N, npos, nzero), flush=True)
    prev = cur
print('ALL %d MINORS OF ORDER <= 6 OF (E(a,b))_{0<=a,b<=%d}: > 0 IFF ADMISSIBLE  wall %.1f s' % (total, N, time.time() - T0))
