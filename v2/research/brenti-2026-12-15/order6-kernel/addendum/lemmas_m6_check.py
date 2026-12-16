#!/usr/bin/env python3
"""Exact sanity checks, at order m = 6, of the order-5 manuscript lemmas that ADDENDUM.md uses for
the collocation factor G and for strictness (D1 and D2 of referee/REPORT.md).

This is NOT a proof step. Each lemma is stated and proved for general m in
../order5/order-kernel/MANUSCRIPT.md (sha256 ad652fdc...) and
../order5/order-kernel/supplement/L4-PROOF.md (sha256 1b01e161...); ADDENDUM.md section 2.1 checks
that by reading the proofs. This script only confirms the m = 6 instances on bounded ranges.

Standard library only; Fraction and integer arithmetic; one process. Written for this revision of
the addendum; it imports nothing from the other scripts in this directory.

Definitions (MANUSCRIPT 1.4, (F1)): M_1 = 1_[0,1); for q >= 2,
M_q(x) = (1/(q-1)!) sum_{i=0}^{q} (-1)^i C(q,i) (x-i)_+^{q-1}.
G_{p,k}(s) = det[M_p(k+1+j-s_l)]_{l,j<m};  mu_i = M_p(i+1/2);  theta = a0 = 8;
Sigma_8 = {1/2, 3/2, ..., 15/2};  s^sigma = (sigma, sigma+1, ..., sigma+m-1).

(TN)  supplement Theorem (L4-TN) at m = 6: det[M_p(y_l - j_r)] >= 0 for random increasing rational y
      (generic, on integers, on half-integers, clustered) and random increasing integers j, p = 1..12.
(R64) supplement Remark 6.4 at m = 6: G_{p,k}(s) = det[M_p(y'_l - j'_r)] with y'_l = -s_{5-l} and
      j'_r = -(k+6-r), and G_{p,k}(s) >= 0, p = 1..12.
(L31) MANUSCRIPT Lemma 3.1 at m = 6: G_{1,k}(s) is 0 or 1, and it is 1 iff ceil(s_l)-k-1 = l for all l.
(E31) MANUSCRIPT (3.1) at m = 6: [M_p(k+1+j-s^sigma_l)] = [mu_{h+j-l}] entrywise, h = k+1/2-sigma.
(L32) MANUSCRIPT Lemma 3.2 with theta = 8, m = 6, 7 <= n <= 67 (p = n-6 <= 61):
      (i)  k <= 7, sigma = k+1/2 in Sigma_8: upper triangular, G = mu_0^6 > 0;
      (ii) n-k <= 7, sigma = k-n+15/2 in Sigma_8: lower triangular, G = mu_{p-1}^6 > 0.
(LTa) MANUSCRIPT Lemma T (a): V_q(h) = 2^{q-1}(q-1)! M_q(h+1/2) obeys V_1 = (1) and
      V_q(h) = (2h+1)V_{q-1}(h) + (2q-2h-1)V_{q-1}(h-1), for q <= 40 and all integers h.
(LT)  MANUSCRIPT Lemma T: det[mu_{h+j-l}]_{l,j<m} > 0 for every 0 <= h <= p-1, p <= 40, m = 1..8.
      m = 7, 8 are included only to illustrate that nothing depends on m <= 6.
(LV)  MANUSCRIPT Lemma V and the Bernstein-minor factorisation of 4.4 at D = 12, r <= 6:
      det[B^12_{i_k}(t_q)] = prod_k C(12,i_k) prod_q (1-t_q)^12 det[x_q^{i_k}], x = t/(1-t);
      it is >= 0, and > 0 when t_1 > 0.
(Z)   MANUSCRIPT 4.2 zero blocks for (m, theta) = (6, 8): among the C(18,6) = 18564 nondecreasing
      tuples in {0..12}^6, those with some c_l >= 8+l number 3060.
"""
import hashlib
import os
import random
import sys
import time
from fractions import Fraction as Fr
from functools import lru_cache
from itertools import combinations_with_replacement
from math import ceil, comb, factorial

T0 = time.time()
M6 = 6
THETA = 8
SIGMA8 = [Fr(2 * i + 1, 2) for i in range(THETA)]
FAIL = []


def report(tag, ok, msg):
    print('[%s] %s: %s' % ('OK' if ok else 'FAIL', tag, msg), flush=True)
    if not ok:
        FAIL.append(tag)


@lru_cache(maxsize=None)
def M(q, x):
    """cardinal B-spline of order q at the rational x, truncated-power formula (F1)."""
    if q == 1:
        return Fr(1) if 0 <= x < 1 else Fr(0)
    if x <= 0 or x >= q:
        return Fr(0)
    s = Fr(0)
    for i in range(q + 1):
        if x > i:
            s += (-1) ** i * comb(q, i) * (x - i) ** (q - 1)
    return s / factorial(q - 1)


def det(A):
    """exact determinant by Gaussian elimination over Fraction (or int, promoted)."""
    A = [[Fr(v) for v in row] for row in A]
    n = len(A)
    d = Fr(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for cc in range(c, n):
                    A[r][cc] -= f * A[c][cc]
    return d


def det_int(A):
    """exact determinant of an integer matrix by fraction-free Bareiss elimination."""
    A = [list(row) for row in A]
    n = len(A)
    sign, prev = 1, 1
    for c in range(n - 1):
        if A[c][c] == 0:
            piv = next((r for r in range(c + 1, n) if A[r][c] != 0), None)
            if piv is None:
                return 0
            A[c], A[piv] = A[piv], A[c]
            sign = -sign
        for r in range(c + 1, n):
            for cc in range(c + 1, n):
                A[r][cc] = (A[r][cc] * A[c][c] - A[r][c] * A[c][cc]) // prev
        prev = A[c][c]
    return sign * A[n - 1][n - 1]


def rand_points(rng, m, p, mode):
    """m strictly increasing rationals; modes: generic, integers, half-integers, clustered."""
    pts = set()
    span = 4 * (p + m)
    while len(pts) < m:
        if mode == 0:
            pts.add(Fr(rng.randrange(-40, 40 * span), 40))
        elif mode == 1:
            pts.add(Fr(rng.randrange(-2, span)))
        elif mode == 2:
            pts.add(Fr(rng.randrange(-4, 2 * span), 2))
        else:
            c = rng.randrange(0, span)
            pts.add(c + Fr(rng.randrange(-5, 6), 1009))
    return sorted(pts)


def G(p, k, s):
    m = len(s)
    return det([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])


# ------------------------------------------------------------------ (TN) and (R64)
rng = random.Random(20261215)
n_tn = n_pos = 0
ok = True
for trial in range(3000):
    p = 1 + trial % 12
    y = rand_points(rng, M6, p, trial % 4)
    if trial % 2 == 0:            # shifts anywhere near the points
        lo, hi = int(y[0]) - p - 2, int(y[-1]) + 3
        js = sorted(rng.sample(range(lo, hi), M6))
    else:                         # shifts adapted to the points (many positive minors)
        js, last = [], None
        for l in range(M6):
            cand = [j for j in range(ceil(y[l]) - p, ceil(y[l]) + 1) if (last is None or j > last)]
            j = rng.choice(cand) if cand else (last + 1)
            js.append(j)
            last = j
    d = det([[M(p, y[l] - js[r]) for r in range(M6)] for l in range(M6)])
    n_tn += 1
    n_pos += d > 0
    if d < 0:
        ok = False
        print('  negative: p=%d y=%s j=%s det=%s' % (p, y, js, d))
report('TN', ok, 'm=6: %d determinants det[M_p(y_l-j_r)], p=1..12, all >= 0 (%d positive)'
       % (n_tn, n_pos))

ok = True
n_r = n_rpos = 0
for trial in range(1200):
    p = 1 + trial % 12
    k = rng.randrange(-3, 10)
    s = rand_points(rng, M6, p, trial % 4)
    if trial % 3 == 0:            # points near the support of the row functions
        s = sorted(set(k + 1 + l - Fr(rng.randrange(1, 40 * p), 40) for l in range(M6)))
        if len(s) < M6:
            continue
    g = G(p, k, s)
    yp = [-s[M6 - 1 - l] for l in range(M6)]
    jp = [-(k + M6 - r) for r in range(M6)]
    g2 = det([[M(p, yp[l] - jp[r]) for r in range(M6)] for l in range(M6)])
    n_r += 1
    n_rpos += g > 0
    if g != g2 or g < 0:
        ok = False
        print('  mismatch: p=%d k=%d s=%s G=%s reoriented=%s' % (p, k, s, g, g2))
report('R64', ok, 'm=6: %d values G_{p,k}(s), p=1..12: equal to the reoriented L4-TN determinant and '
       '>= 0 (%d positive)' % (n_r, n_rpos))

# ------------------------------------------------------------------ (L31)
ok = True
n1 = n1one = 0
for trial in range(2000):
    k = rng.randrange(-3, 9)
    if trial % 2 == 0:            # s_l in (k+l, k+l+1]: the identity pattern, G should be 1
        s = [k + l + Fr(rng.randrange(1, 9), 8) for l in range(M6)]
    else:
        s = rand_points(rng, M6, 1, trial % 4)
    g = G(1, k, s)
    ident = all(ceil(s[l]) - k - 1 == l for l in range(M6))
    n1 += 1
    n1one += g == 1
    if g not in (0, 1) or (g == 1) != ident:
        ok = False
        print('  Lemma 3.1 fails: k=%d s=%s G=%s' % (k, s, g))
report('L31', ok, 'm=6, p=1: %d values G_{1,k}(s) are in {0,1}, and = 1 exactly in the %d identity '
       'cases' % (n1, n1one))

# ------------------------------------------------------------------ (E31) and (L32)
ok31 = ok32 = True
n31 = n32i = n32ii = 0
for n in range(THETA - 1, THETA + 60):
    p = n + 2 - THETA
    mu = lambda i: M(p, Fr(2 * i + 1, 2))
    for k in range(0, n + 1):
        for sigma in SIGMA8:
            h = k + Fr(1, 2) - sigma
            if h.denominator != 1:
                ok31 = False
            h = int(h)
            if p <= 20:
                A = [[M(p, k + 1 + j - (sigma + l)) for j in range(M6)] for l in range(M6)]
                if any(A[l][j] != mu(h + j - l) for l in range(M6) for j in range(M6)):
                    ok31 = False
                n31 += 1
        cases = []
        if k <= THETA - 1:
            cases.append(('i', k + Fr(1, 2)))
        if n - k <= THETA - 1:
            cases.append(('ii', k - n + THETA - Fr(1, 2)))
        for which, sigma in cases:
            A = [[M(p, k + 1 + j - (sigma + l)) for j in range(M6)] for l in range(M6)]
            if sigma not in SIGMA8:
                ok32 = False
            if which == 'i':
                tri = all(A[l][j] == 0 for l in range(M6) for j in range(l))
                diag = mu(0)
                n32i += 1
            else:
                tri = all(A[l][j] == 0 for l in range(M6) for j in range(l + 1, M6))
                diag = mu(p - 1)
                n32ii += 1
            if not (tri and all(A[l][l] == diag for l in range(M6)) and diag > 0
                    and det(A) == diag ** M6):
                ok32 = False
                print('  Lemma 3.2(%s) fails: n=%d k=%d' % (which, n, k))
report('E31', ok31, 'm=6: h = k+1/2-sigma is an integer for all 7<=n<=67, 0<=k<=n, sigma in Sigma_8; '
       'matrix = [mu_{h+j-l}] entrywise in the %d cases with p <= 20' % n31)
report('L32', ok32, 'theta=8, m=6, 7<=n<=67: case (i) %d staircases upper triangular with G = mu_0^6 > 0; '
       'case (ii) %d lower triangular with G = mu_{p-1}^6 > 0; every sigma in Sigma_8' % (n32i, n32ii))

# ------------------------------------------------------------------ (LTa) and (LT)
QMAX = 40
V = {1: [1]}
for q in range(2, QMAX + 1):
    prev = V[q - 1]
    get = lambda h: prev[h] if 0 <= h < len(prev) else 0
    V[q] = [(2 * h + 1) * get(h) + (2 * q - 2 * h - 1) * get(h - 1) for h in range(q)]
ok = True
for q in range(1, QMAX + 1):
    scale = 2 ** (q - 1) * factorial(q - 1)
    for h in range(-2, q + 2):
        lhs = scale * M(q, Fr(2 * h + 1, 2))
        rhs = V[q][h] if 0 <= h < q else 0
        if lhs != rhs or (0 <= h < q and rhs <= 0):
            ok = False
report('LTa', ok, 'V_q(h) = 2^(q-1)(q-1)! M_q(h+1/2) obeys the recurrence of Lemma T(a) and is a '
       'positive integer exactly for 0<=h<=q-1, q<=%d (e.g. V_4 = %s)' % (QMAX, V[4]))

ok = True
nT = 0
for m in range(1, 9):
    for p in range(1, QMAX + 1):
        get = lambda i: V[p][i] if 0 <= i < p else 0
        for h in range(0, p):
            d = det_int([[get(h + j - l) for j in range(m)] for l in range(m)])
            nT += 1
            if d <= 0:
                ok = False
                print('  Lemma T fails: m=%d p=%d h=%d det=%d' % (m, p, h, d))
report('LT', ok, '%d determinants det[V_p(h+j-l)]_{l,j<m} (a positive multiple of det[mu_{h+j-l}]) are '
       '> 0 for m=1..8, p<=%d, 0<=h<=p-1' % (nT, QMAX))

# ------------------------------------------------------------------ (LV)
D = 12
ok = True
nV = nV0 = 0
for trial in range(4000):
    r = 1 + trial % 6
    iota = sorted(rng.sample(range(D + 1), r))
    ts = set()
    if trial % 4 == 0:
        ts.add(Fr(0))
    while len(ts) < r:
        ts.add(Fr(rng.randrange(0, 997), 997))
    ts = sorted(ts)
    B = [[comb(D, iota[kk]) * t ** iota[kk] * (1 - t) ** (D - iota[kk]) for t in ts] for kk in range(r)]
    dB = det(B)
    xs = [t / (1 - t) for t in ts]
    dX = det([[x ** iota[kk] for x in xs] for kk in range(r)])
    fac = Fr(1)
    for kk in range(r):
        fac *= comb(D, iota[kk])
    for t in ts:
        fac *= (1 - t) ** D
    nV += 1
    nV0 += ts[0] == 0
    if dB != fac * dX or dB < 0 or dX < 0 or (ts[0] > 0 and dX <= 0):
        ok = False
        print('  Lemma V fails: iota=%s t=%s' % (iota, ts))
report('LV', ok, 'D=12, r=1..6: %d Bernstein minors det[B^12_{i_k}(t_q)] equal the factorised generalised '
       'Vandermonde, all >= 0, and > 0 whenever t_1 > 0 (%d cases with t_1 = 0)' % (nV, nV0))

# ------------------------------------------------------------------ (Z)
tops = list(combinations_with_replacement(range(THETA + M6 - 1), M6))
nz = sum(1 for c in tops if any(c[l] >= THETA + l for l in range(M6)))
report('Z', len(tops) == 18564 and nz == 3060,
       '(6,8): %d top tuples, %d with a zero block (c_l >= 8+l for some l); 3060 expected' % (len(tops), nz))

print('%s  wall %.1f s' % ('ALL LEMMA CHECKS AT m = 6 PASSED' if not FAIL else 'FAILURES: %s' % FAIL,
                           time.time() - T0))
sys.exit(1 if FAIL else 0)
