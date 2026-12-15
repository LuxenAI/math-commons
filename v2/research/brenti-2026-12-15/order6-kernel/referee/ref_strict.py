#!/usr/bin/env python3
"""Referee checks of the m-dependent finite steps of ADDENDUM.md (a0 = 8, m <= 6).

R-E   Eulerian numbers: recurrence == permutation count (n+1 <= 8) == alternating sum (n <= 40).
R-L1  E(N,k) = (N+1)! M_{N+2}(k+1), 0 <= N <= 30, -2 <= k <= N+2 (convolution pieces), and
      convolution pieces == truncated-power formula at rational points.
R-S1  K_{m,8}(sigma + l, l<m) > 0 for m = 1..6, sigma in {1/2,..,15/2}; m = 6 values compared
      with ../logs/strict_check6_out.txt.  Also: two determinant routines (Gauss, Laplace).
R-W   window: for m = 1..6, 7 <= n <= 7+PMAX-1, 0 <= k <= n: p = n-6 >= 1, sigma in S1 set,
      k+1-p < sigma < k+1, and the collocation det G = det[M_p(k+1+j-s*_l)] > 0 exactly.
R-S2  D_m(n,k) > 0 for m = 1..6, 0 <= k <= n <= 6 (Laplace determinants of the recurrence E),
      the 28 m = 6 values compared with ../logs/strict_check6_out.txt.
R-CL  closure (i) spot check: K_{6,8}(s_0..s_4, s_5) = M_13(s_5) K_{5,8}(s_0..s_4) for
      s_5 in (12,13), exact, at random rational points.
"""
import os, sys, random, time
from fractions import Fraction as Fr
from math import factorial
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refspline import M, M_tp, E, E_perm, E_alt, fdet, ldet, pieces

T0 = time.time()
PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 100
A0 = 8
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = open(os.path.join(HERE, '..', 'logs', 'strict_check6_out.txt')).read()


def ok(tag, msg):
    print('[OK] %s: %s' % (tag, msg), flush=True)


# R-E
for n in range(0, 8):
    assert E_perm(n) == [E(n, k) for k in range(n + 1)], n
for n in range(0, 41):
    for k in range(-1, n + 2):
        assert E_alt(n, k) == E(n, k), (n, k)
ok('R-E', 'recurrence == permutation count for n+1 <= 8, == alternating-sum formula for n <= 40')

# R-L1
rng = random.Random(7)
cnt = 0
for q in range(1, 20):
    for _ in range(60):
        x = Fr(rng.randint(-3 * 64, (q + 2) * 64), 64) + Fr(rng.randint(0, 6), 7 * 64)
        assert M(q, x) == M_tp(q, x), (q, x)
        cnt += 1
ok('R-L1a', 'convolution pieces == truncated-power formula at %d rational points, q = 1..19' % cnt)
cnt = 0
for N in range(0, 31):
    for k in range(-2, N + 3):
        assert E(N, k) == factorial(N + 1) * M(N + 2, k + 1), (N, k)
        cnt += 1
ok('R-L1', 'E(N,k) = (N+1)! M_{N+2}(k+1), 0<=N<=30, -2<=k<=N+2 (%d values)' % cnt)

# R-S1
sig = [Fr(2 * t + 1, 2) for t in range(A0)]
mins = {}
for m in range(1, 7):
    vals = []
    for s in sig:
        A = [[M(A0 + i, s + l) for l in range(m)] for i in range(m)]
        K = fdet(A)
        assert K == ldet(A), ('det mismatch', m, s)
        assert K > 0, ('S1 fails', m, s, K)
        vals.append((K, s))
        if m == 6:
            needle = 'K_{6,8}(%s + l, l=0..5) = %s ' % (s, K)
            assert needle in LOG, ('S1 value differs from log', s)
    mn = min(vals)
    ok('R-S1', 'm=%d: K_{%d,8}(sigma+l) > 0 for all 8 sigma; min %.4e at sigma=%s%s'
       % (m, m, float(mn[0]), mn[1], '; all 8 values equal the strict_check6 log' if m == 6 else ''))
for s in (Fr(-1, 2), Fr(17, 2)):
    assert fdet([[M(A0 + i, s + l) for l in range(6)] for i in range(6)]) == 0

# R-W  (M_p at half-integers: table by convolution pieces would be slow for large p; use
#        truncated powers and cross-check against the convolution pieces for p <= 30)
half = {}


def Mh(p, x):
    key = (p, x)
    if key not in half:
        half[key] = M_tp(p, x)
    return half[key]


for p in range(1, 31):
    for t in range(-2, 2 * p + 3):
        x = Fr(2 * t + 1, 2)
        assert Mh(p, x) == M(p, x)
ncase = 0
gcache = {}
for n in range(A0 - 1, A0 - 1 + PMAX):
    p = n + 2 - A0
    assert p >= 1
    for k in range(0, n + 1):
        s = Fr(2 * min(k + 1, A0) - 1, 2)
        assert s in sig
        assert k + 1 - p < s < k + 1, ('window', n, k)
        c = k + 1 - s
        assert 0 < c < p
        if (p, c) not in gcache:
            G = []
            for m in range(1, 7):
                Gm = fdet([[Mh(p, k + 1 + j - (s + l)) for j in range(m)] for l in range(m)])
                G.append(Gm)
            gcache[(p, c)] = G
        for m in range(1, 7):
            assert all(Mh(p, k + 1 + l - (s + l)) > 0 for l in range(m))
            assert gcache[(p, c)][m - 1] > 0, ('G', m, n, k)
            ncase += 1
ok('R-W', 'window inequality, positive diagonal and G(s*) > 0 for m=1..6, 7<=n<=%d, 0<=k<=n '
   '(%d cases, p <= %d, %d distinct (p,c))' % (A0 - 2 + PMAX, ncase, PMAX, len(gcache)))

# R-S2
need6 = 0
for m in range(1, 7):
    for n in range(0, 7):
        for k in range(0, n + 1):
            d = ldet([[E(n + i, k + j) for j in range(m)] for i in range(m)])
            assert d > 0, (m, n, k, d)
            if m == 6:
                assert ('S2 needed: D_6(%d,%d) = %d\n' % (n, k, d)) in LOG, (n, k)
                need6 += 1
ok('R-S2', 'D_m(n,k) > 0 for m=1..6, 0<=k<=n<=6 (Laplace on recurrence E); %d m=6 values equal the log' % need6)

# R-CL
rng = random.Random(11)
for _ in range(40):
    pts = sorted({Fr(rng.randint(0, 12 * 97), 97) for _ in range(5)})
    if len(pts) < 5:
        continue
    pts = pts[:5]
    s5 = 12 + Fr(rng.randint(1, 96), 97)
    if pts[-1] >= s5:
        continue
    K6 = fdet([[M(A0 + i, x) for x in pts + [s5]] for i in range(6)])
    K5 = fdet([[M(A0 + i, x) for x in pts] for i in range(5)])
    assert K6 == M(13, s5) * K5 and M(13, s5) > 0
ok('R-CL', 'K_{6,8}(s_0..s_4,s_5) = M_13(s_5) K_{5,8}(s_0..s_4) for s_5 in (12,13) at random points')
print('ALL REFEREE STRICT CHECKS PASSED  wall %.1f s' % (time.time() - T0))
