#!/usr/bin/env python3
"""Auxiliary exact checks for MANUSCRIPT.md (standard library + sympy for one root count).

Run from order-kernel/:  python3 -B manuscript-aux/aux_checks.py > manuscript-aux/aux_checks_out.txt
Parts (all exact; Fractions / Python integers):
  P0  E(n,k) from the recurrence equals the permutation count by descents (brute force, n <= 7).
  D4  certificate JSON: recompute, from tops+tree alone, the number of minors at every node
      (prod_g C(D+1, r_g)) and split it into leaf minors and split-node minors; compare with the
      informational stats block written by gen.py.
  Z   all-zero leaves: number of nondecreasing cell tuples with some c_l >= a+l (zero block).
  S1  K_{m,a0}(sigma, sigma+1, ..., sigma+m-1) for every sigma in {1/2, ..., a0-1/2} (exact values).
  S2  D_m(n,k) for 0 <= k <= n <= a0-2 (exact values; the range where R1 does not apply).
  W   window: for a0-1 <= n <= a0+NW and 0 <= k <= n, classify (i) k <= a0-1, (ii) n-k <= a0-1,
      (iii) interior; in (i),(ii) build the literal G = det[M_p(k+1+j-s_l)] at s_l = sigma+l and
      check it is triangular with positive diagonal (n <= a0+40); in (iii) check 1 <= h <= p-1.
  T   Lemma T (strictness of G at half-integer staircases without Schoenberg-Whitney):
      V_p(h) := 2^(p-1)(p-1)! M_p(h+1/2) satisfies the type-B Eulerian recurrence (p <= 40),
      P_p(z) = sum_h V_p(h) z^h has p-1 distinct negative real roots (sympy exact count, p <= PT),
      and the Toeplitz minors det[V_p(h+j-l)]_{l,j<m} are > 0 for m <= 5, 0 <= h <= p-1 (p <= 40).
"""
import json, sys, os, time
from fractions import Fraction as Fr
from math import comb, factorial, floor
from itertools import permutations, combinations_with_replacement

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, '..', 'certifier')
A0 = {2: 1, 3: 4, 4: 5, 5: 7}
NW = 300
PT = 50


def log(*a):
    print(*a, flush=True)


def M(q, x):
    """cardinal B-spline, truncated powers, (y)_+^0 = [y >= 0]."""
    x = Fr(x)
    if x < 0 or x >= q:
        return Fr(0)
    s = Fr(0)
    for i in range(q + 1):
        y = x - i
        if y < 0:
            break
        s += (-1) ** i * comb(q, i) * (y ** (q - 1) if q > 1 else 1)
    return s / factorial(q - 1)


def det(A):
    A = [[Fr(x) for x in r] for r in A]
    n = len(A)
    d = Fr(1)
    for i in range(n):
        p = next((r for r in range(i, n) if A[r][i] != 0), None)
        if p is None:
            return Fr(0)
        if p != i:
            A[i], A[p] = A[p], A[i]
            d = -d
        d *= A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            if f:
                for c in range(i, n):
                    A[r][c] -= f * A[i][c]
    return d


E = {}
for n in range(0, 80):
    for k in range(0, n + 1):
        E[(n, k)] = 1 if n == 0 else (k + 1) * E.get((n - 1, k), 0) + (n - k + 1) * E.get((n - 1, k - 1), 0)


def Ev(n, k):
    return E.get((n, k), 0)


# ---------------- P0
for n in range(0, 8):
    cnt = [0] * (n + 1)
    for p in permutations(range(n + 1)):
        cnt[sum(1 for i in range(n) if p[i] > p[i + 1])] += 1
    assert cnt == [Ev(n, k) for k in range(n + 1)], n
log('P0 ok: E(n,k) (recurrence) = #permutations of [n+1] with k descents, n <= 7')
for N in range(0, 30):
    for k in range(-2, N + 3):
        assert Ev(N, k) == factorial(N + 1) * M(N + 2, k + 1)
log('L1 ok: E(N,k) = (N+1)! M_{N+2}(k+1) for N < 30, -2 <= k <= N+2 (truncated powers)')


# ---------------- D4
def groups(pat):
    g, s = [], 0
    for l in range(1, len(pat) + 1):
        if l == len(pat) or pat[l] != pat[s]:
            g.append((s, l))
            s = l
    return g


def nminors(pat, D):
    r = 1
    for s, e in groups(pat):
        r *= comb(D + 1, e - s)
    return r


def children(pat, l):
    c, num, L = pat[l]
    lo, hi = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
    for s, e in groups(pat):
        if s <= l < e:
            break
    r = e - s
    return [pat[:s] + (lo,) * k + (hi,) * (r - k) + pat[e:] for k in range(r, -1, -1)]


log('D4: minors per node recomputed from tops+tree (gen.py adds len(minors) at EVERY visited node)')
for m, a in sorted(A0.items()):
    fn = os.path.join(CERT, 'cert_m%d_a%d.json' % (m, a))
    d = json.load(open(fn))
    D = d['D']
    assert d['tops'] == [list(t) for t in combinations_with_replacement(range(D + 1), m)]
    leaves = splits = lm = sm = maxL = 0
    for top, codes in zip(d['tops'], d['tree']):
        it = iter(codes)

        def rec(pat):
            global leaves, splits, lm, sm, maxL
            code = next(it)
            if code == -1:
                leaves += 1
                lm += nminors(pat, D)
                return
            splits += 1
            sm += nminors(pat, D)
            maxL = max(maxL, pat[code][2] + 1)
            for ch in children(pat, code):
                rec(ch)
        rec(tuple((c, 0, 0) for c in top))
        assert next(it, None) is None
    st = d['stats']
    log('  (%d,%d): nodes %d = leaves %d + split nodes %d; leaf minors %d + split-node minors %d = %d; '
        'stats: nodes %d leaves %d minors %d maxL %d time %r'
        % (m, a, leaves + splits, leaves, splits, lm, sm, lm + sm, st['nodes'], st['leaves'], st['minors'],
           st['maxL'], st['time']))
    assert st['nodes'] == leaves + splits and st['leaves'] == leaves and st['minors'] == lm + sm and st['maxL'] == maxL
log('D4 ok: stats.minors = leaf minors + minors evaluated at split nodes, in all four files')

# ---------------- Z
for m, a in sorted(A0.items()):
    D = a + m - 2
    z = sum(1 for t in combinations_with_replacement(range(D + 1), m) if any(t[l] >= a + l for l in range(m)))
    log('Z (%d,%d): %d of %d top cell tuples have some c_l >= a+l (K identically 0 there)' % (m, a, z, comb(D + m, m)))


# ---------------- S1
def K(m, a, s):
    return det([[M(a + i, s[l]) for l in range(m)] for i in range(m)])


log('S1: exact K_{m,a0}(sigma+l) at half-integer staircases')
for m, a in sorted(A0.items()):
    vals = []
    for h in range(a):
        sig = Fr(2 * h + 1, 2)
        v = K(m, a, [sig + l for l in range(m)])
        assert v > 0, (m, a, sig)
        vals.append((sig, v))
    # sigma = a0-1/2: triangular, diagonal M_{a0+l}(1/2)
    tri = Fr(1)
    for l in range(m):
        tri *= M(a + l, Fr(1, 2))
    assert vals[-1][1] == tri
    log('  (%d,%d): %s' % (m, a, '; '.join('sigma=%s: %s' % (s, v) for s, v in vals)))
    log('  (%d,%d): min %s at sigma=%s; value at sigma=a0-1/2 equals prod_l M_{a0+l}(1/2)'
        % (m, a, min(v for _, v in vals), min(vals, key=lambda x: x[1])[0]))
log('S1 ok')

# ---------------- S2
log('S2: exact D_m(n,k) for 0 <= k <= n <= a0-2')
cnt = 0
for m, a in sorted(A0.items()):
    for n in range(0, a - 1):
        row = []
        for k in range(0, n + 1):
            v = det([[Ev(n + i, k + j) for j in range(m)] for i in range(m)])
            assert v > 0 and v.denominator == 1
            row.append(int(v))
            cnt += 1
        log('  m=%d n=%d: D_m(n,k), k=0..n: %s' % (m, n, row))
log('S2 ok: %d values, all > 0' % cnt)

# ---------------- W
log('W: window cases')
for m, a in sorted(A0.items()):
    c = {'i': 0, 'ii': 0, 'iii': 0}
    lit = 0
    for n in range(a - 1, a + NW + 1):
        p = n + 2 - a
        for k in range(0, n + 1):
            cases = []
            if k <= a - 1:
                cases.append(('i', Fr(2 * k + 1, 2)))
            if n - k <= a - 1:
                cases.append(('ii', Fr(2 * (k - n + a) - 1, 2)))
            if not cases:
                h = k - a + 1
                assert k >= a and n - k >= a and 1 <= h <= p - 1
                c['iii'] += 1
                continue
            c[cases[0][0]] += 1
            for tag, sig in cases:
                assert Fr(1, 2) <= sig <= a - Fr(1, 2) and (sig - Fr(1, 2)).denominator == 1
                if n <= a + 40:
                    G = [[M(p, k + 1 + j - (sig + l)) for j in range(m)] for l in range(m)]
                    up = all(G[l][j] == 0 for l in range(m) for j in range(l))
                    lo = all(G[l][j] == 0 for l in range(m) for j in range(l + 1, m))
                    assert (up if tag == 'i' else lo) and all(G[l][l] > 0 for l in range(m))
                    lit += 1
    log('  (%d,%d), n in [%d,%d]: case (i) %d, case (ii) only %d, interior (iii) %d; literal triangular G checked %d'
        % (m, a, a - 1, a + NW, c['i'], c['ii'], c['iii'], lit))
log('W ok')

# ---------------- T
V = {1: [1]}
for q in range(2, PT + 1):
    prev = V[q - 1]
    V[q] = [(2 * h + 1) * (prev[h] if h < q - 1 else 0) + (2 * q - 2 * h - 1) * (prev[h - 1] if h >= 1 else 0)
            for h in range(q)]
for p in range(1, 41):
    assert V[p] == [2 ** (p - 1) * factorial(p - 1) * M(p, Fr(2 * h + 1, 2)) for h in range(p)]
log('T1 ok: V_p(h) = 2^(p-1)(p-1)! M_p(h+1/2) obeys V_q(h) = (2h+1)V_{q-1}(h) + (2q-2h-1)V_{q-1}(h-1) (p <= 40); '
    'V_p = type-B Eulerian numbers B(p-1,.), e.g. V_4 = %r' % (V[4],))
import sympy
z = sympy.Symbol('z')
for p in range(2, PT + 1):
    P = sympy.Poly(list(reversed(V[p])), z)
    sq = sympy.Poly(sympy.gcd(P, P.diff(z)), z)
    assert sq.degree() == 0, p                       # squarefree: simple roots
    nneg = P.count_roots(-sympy.oo, 0)
    assert nneg == p - 1 and P.eval(0) != 0, (p, nneg)
log('T2 ok: P_p(z) = sum_h V_p(h) z^h is squarefree with p-1 real roots in (-oo,0), 2 <= p <= %d (sympy exact)' % PT)
cntT = 0
for p in range(1, 41):
    for h in range(p):
        for m in range(1, 6):
            T = [[(V[p][h + j - l] if 0 <= h + j - l < p else 0) for j in range(m)] for l in range(m)]
            assert det(T) > 0
            cntT += 1
log('T3 ok: det[V_p(h+j-l)]_{l,j<m} > 0 for 1 <= p <= 40, 0 <= h <= p-1, 1 <= m <= 5 (%d determinants)' % cntT)
log('ALL AUX CHECKS PASSED (%.1f s)' % (time.time() - T0))
