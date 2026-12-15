#!/usr/bin/env python3
"""
ae_checks.py -- exact sanity checks for ../GLUING-AE.md (the almost-everywhere gluing theorem).

Everything is computed from the definitions, with Python integers and fractions.Fraction.
No floating point is used anywhere. Nothing is imported from the repository; the only files
read are the order7plus chain certificates (section D) and the recorded K-witnesses (G1).

Run from anywhere (paths are resolved relative to this file):

    nice python3 -I -B ae_checks.py                     # sections A B P C D H G on the small chains
    nice python3 -I -B ae_checks.py --chains 10,17 --only C --extra 0 --points-json logs/cae_points_m10_a17.json

Sections (tags as in GLUING-AE.md section 9):
  A  B-spline definitions: pieces by repeated integration, M_{q+1}(x) = int_{x-1}^{x} M_q, against
     truncated powers; two-sided derivatives at the knots up to order q-2, jump at order q-1.
  P  polynomiality per cell: on an open cell of D, H equals the polynomial built from the pieces.
  B  confluent limit (GLUING-AE Lemma 3.2): D(h) = K_{m-1,a+1}(a + h y, x) as an exact polynomial
     in h has no term below h^{C(n,2)}; its h^{C(n,2)} coefficient is V(y) H(x) / prod_{k<n} k!;
     Q(a,...,a) = H(x)/prod k! does not depend on the direction y; D(h0) equals a direct
     evaluation of K; H(x) >= 0 and D(h0) >= 0 (certified chains).
  C  (C_ae) gate: for every stage mu >= 3 of a chain, every 2 <= n0 <= mu-1 and every cell of
     D^{(mu,b)}_{n0}: one exact evaluation of H at a rational interior point, required > 0
     (an exact 0 triggers a retry at a new point; a negative value is a FAIL). Optional extra
     points per cell, required >= 0 (consistency with Lemma 3.2).
  D  consistency with the order7plus strict census: the cells of each (C) item equal the
     certificate's tops, and every certificate item passed; section C found only positive values.
  H  structure of the a.e. proof: push chains with free auxiliary points j (not of the form
     a - h tau); the Pluecker identity holds exactly and every factor has the claimed sign.
  G  controls. G1: chain (6,7) satisfies (B_ae) and (C_ae) but not (A), and K_{6,7} < 0 at the
     recorded witnesses, so (A) cannot be dropped. G2: a pair (m,a) whose lower stage kernel has
     negative values; search for H < 0 on D and confirm that the confluent limit produces a
     negative value of the lower kernel. G3: synthetic H == 0 and sign-flipped H are rejected.
"""
import argparse
import hashlib
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr
from math import comb, factorial, gcd

HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = os.path.normpath(os.path.join(HERE, '..', '..', 'order7plus', 'certs'))
WITNESSES = os.path.normpath(os.path.join(HERE, '..', '..', 'order5', 'order-kernel', 'hunter',
                                          'witnesses_final.json'))

FAILS = []
NCHECK = [0]


def check(tag, ok, msg):
    NCHECK[0] += 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ': ' + msg, flush=True)
    if not ok:
        FAILS.append(tag)


# ----------------------------------------------------------------------------------------------
# polynomials over Q (lists of Fractions, lowest degree first)
# ----------------------------------------------------------------------------------------------

def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def padd(p, q):
    n = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def psub(p, q):
    n = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else 0) - (q[i] if i < len(q) else 0) for i in range(n)])


def pmul(p, q):
    if not p or not q:
        return []
    r = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a == 0:
            continue
        for j, b in enumerate(q):
            r[i + j] += a * b
    return trim(r)


def pscale(p, c):
    return trim([c * a for a in p])


def peval(p, x):
    r = Fr(0)
    for a in reversed(p):
        r = r * x + a
    return r


def pint(p):
    """antiderivative with constant term 0"""
    return trim([Fr(0)] + [Fr(a) / (i + 1) for i, a in enumerate(p)])


def pder(p, k=1):
    for _ in range(k):
        p = trim([i * p[i] for i in range(1, len(p))])
    return p


def pshift(p, s):
    """the polynomial x -> p(x + s)"""
    r = []
    for a in reversed(p):
        r = padd(pmul(r, [Fr(s), Fr(1)]), [Fr(a)])
    return r


def pdivexact(p, d):
    p = trim(p)
    d = trim(d)
    assert d, 'division by the zero polynomial'
    if not p:
        return []
    q = [Fr(0)] * max(1, len(p) - len(d) + 1)
    r = list(p)
    while len(r) >= len(d) and r:
        c = r[-1] / d[-1]
        k = len(r) - len(d)
        q[k] = c
        for i, a in enumerate(d):
            r[i + k] -= c * a
        r = trim(r)
    assert not r, 'inexact polynomial division in Bareiss'
    return trim(q)


def det_poly(M):
    """Bareiss over Q[h]; exact division is valid in the integral domain Q[h]."""
    n = len(M)
    A = [[trim(e) for e in row] for row in M]
    sign = 1
    prev = [Fr(1)]
    for k in range(n - 1):
        if not A[k][k]:
            for r in range(k + 1, n):
                if A[r][k]:
                    A[k], A[r] = A[r], A[k]
                    sign = -sign
                    break
            else:
                return []
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = pdivexact(psub(pmul(A[i][j], A[k][k]), pmul(A[i][k], A[k][j])), prev)
        prev = A[k][k]
    return pscale(A[n - 1][n - 1], sign)


# ----------------------------------------------------------------------------------------------
# exact linear algebra
# ----------------------------------------------------------------------------------------------

def det_int(M):
    """fraction-free Bareiss over Z"""
    n = len(M)
    A = [list(r) for r in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    A[k], A[r] = A[r], A[k]
                    sign = -sign
                    break
            else:
                return 0
        akk = A[k][k]
        for i in range(k + 1, n):
            aik = A[i][k]
            Ai = A[i]
            Ak = A[k]
            for j in range(k + 1, n):
                Ai[j] = (Ai[j] * akk - aik * Ak[j]) // prev
        prev = akk
    return sign * A[n - 1][n - 1]


def det_frac(M):
    """Gaussian elimination over Q (independent of det_int)"""
    n = len(M)
    A = [[Fr(e) for e in r] for r in M]
    d = Fr(1)
    for k in range(n):
        piv = next((r for r in range(k, n) if A[r][k] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            d = -d
        d *= A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] / A[k][k]
            if f:
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    return d


def lcm(a, b):
    return a // gcd(a, b) * b


def sgn(v):
    return (v > 0) - (v < 0)


# ----------------------------------------------------------------------------------------------
# cardinal B-splines from the definition
# ----------------------------------------------------------------------------------------------

def M(q, x):
    """M_q(x), q >= 2, by truncated powers: (1/(q-1)!) sum_l (-1)^l C(q,l) (x-l)_+^{q-1}"""
    x = Fr(x)
    if x <= 0 or x >= q:
        return Fr(0)
    fl = x.numerator // x.denominator
    s = sum((-1) ** l * comb(q, l) * (x - l) ** (q - 1) for l in range(0, min(fl, q) + 1))
    return s / factorial(q - 1)


def Mder(q, k, x):
    """k-th derivative of M_q at x (two-sided when k <= q-2, also at integers)"""
    assert k <= q - 2
    x = Fr(x)
    if x <= 0 or x >= q:
        return Fr(0)
    fl = x.numerator // x.denominator
    s = sum((-1) ** l * comb(q, l) * (x - l) ** (q - 1 - k) for l in range(0, min(fl, q) + 1))
    return s / factorial(q - 1 - k)


def pieces_by_integration(qmax):
    """P[q][j] = polynomial equal to M_q on [j, j+1], from M_1 = 1_[0,1) and
    M_{q+1}(x) = int_{x-1}^{j} P[q][j-1] + int_{j}^{x} P[q][j] for x in [j, j+1]."""
    P = {1: {0: [Fr(1)]}}
    for q in range(1, qmax):
        A = {j: pint(P[q][j]) for j in P[q]}
        new = {}
        for j in range(0, q + 1):
            poly = []
            if j - 1 in A:
                Al = A[j - 1]
                poly = padd(poly, [peval(Al, Fr(j))])
                poly = psub(poly, pshift(Al, -1))
            if j in A:
                Ar = A[j]
                poly = padd(poly, Ar)
                poly = psub(poly, [peval(Ar, Fr(j))])
            new[j] = trim(poly)
        P[q + 1] = new
    return P


def int_rows(qs, cols_deriv_at, deriv_orders, xs):
    """Integer matrix with row i = S_i * (M_{q_i}^{(k)}(b) for k in deriv_orders, M_{q_i}(x) for x in xs),
    S_i = (q_i - 1)! Q^{q_i - 1} > 0, Q the common denominator of xs. Returns (rows, prod S_i)."""
    Q = 1
    for x in xs:
        Q = lcm(Q, x.denominator)
    rows = []
    scale = 1
    pts = [(x.numerator * (Q // x.denominator), x.numerator // x.denominator) for x in xs]
    for q in qs:
        Qp = Q ** (q - 1)
        S = factorial(q - 1) * Qp
        scale *= S
        row = []
        b = cols_deriv_at
        for k in deriv_orders:
            s = sum((-1) ** l * comb(q, l) * (b - l) ** (q - 1 - k) for l in range(0, min(b, q) + 1))
            row.append(Qp * (factorial(q - 1) // factorial(q - 1 - k)) * s)
        for (p, fl) in pts:
            if p <= 0:
                row.append(0)
                continue
            row.append(sum((-1) ** l * comb(q, l) * (p - l * Q) ** (q - 1)
                           for l in range(0, min(fl, q) + 1)))
        rows.append(row)
    return rows, scale


def H_int(mu, b, n0, xs):
    """(integer determinant, positive scale) with H^{(mu,b)}_{n0-1}(x) = det/scale."""
    qs = [b + 1 + i for i in range(mu - 1)]
    rows, scale = int_rows(qs, b, list(range(n0 - 1)), [Fr(x) for x in xs])
    return det_int(rows), scale


def H_value(mu, b, n0, xs):
    d, s = H_int(mu, b, n0, xs)
    return Fr(d, s)


def H_frac(mu, b, n0, xs):
    """H by Fractions and the truncated-power derivative formula (independent path)."""
    qs = [b + 1 + i for i in range(mu - 1)]
    rows = []
    for q in qs:
        rows.append([Mder(q, k, b) for k in range(n0 - 1)] + [M(q, x) for x in xs])
    return det_frac(rows)


def K_int(mu, b, s):
    qs = [b + i for i in range(mu)]
    rows, scale = int_rows(qs, 0, [], [Fr(x) for x in s])
    return det_int(rows), scale


def K_value(mu, b, s):
    d, sc = K_int(mu, b, s)
    return Fr(d, sc)


# ----------------------------------------------------------------------------------------------
# regions and cells
# ----------------------------------------------------------------------------------------------

def cells(b, n0, N):
    """cells of D^{(mu,b)}_{n0}: integer c with b <= c_1 <= ... <= c_N, c_r <= b+n0+r-2"""
    out = []

    def rec(r, prev, cur):
        if r > N:
            out.append(tuple(cur))
            return
        for c in range(prev, b + n0 + r - 2 + 1):
            cur.append(c)
            rec(r + 1, c, cur)
            cur.pop()
    rec(1, b, [])
    return out


def point_in_cell(c, rng, den=1009):
    """a rational point of the open cell {c_r < x_r < c_r+1, x_1 < ... < x_N}"""
    x = []
    r = 0
    N = len(c)
    while r < N:
        g = 1
        while r + g < N and c[r + g] == c[r]:
            g += 1
        for k in range(g):
            u = Fr(rng.randint(1, den - 1), den)
            x.append(c[r] + (k + u) / g)
        r += g
    return x


def in_D(b, n0, x):
    N = len(x)
    if not (b < x[0]):
        return False
    for r in range(N):
        if x[r].denominator == 1:
            return False
        if not (x[r] < b + n0 + (r + 1) - 1):
            return False
        if r and not (x[r - 1] < x[r]):
            return False
    return True


def in_Omega(mu, b, s):
    if not (0 < s[0]):
        return False
    for l in range(mu):
        if l and not (s[l - 1] < s[l]):
            return False
        if not (s[l] < b + l):
            return False
    return True


def in_Omega_circ(mu, b, s):
    return in_Omega(mu, b, s) and all(not (x.denominator == 1 and b <= x <= b + mu - 1) for x in s)


def chain_items(m, a):
    """(C_ae) items of Corollary 5.1_ae: stages mu = 3..m, b = a+m-mu, 2 <= n0 <= mu-1"""
    items = []
    for mu in range(3, m + 1):
        b = a + m - mu
        for n0 in range(2, mu):
            items.append((mu, b, n0))
    return items


def rand_frac(rng, lo, hi, den=997):
    """random rational strictly inside (lo, hi)"""
    lo = Fr(lo)
    hi = Fr(hi)
    return lo + (hi - lo) * Fr(rng.randint(1, den - 1), den)


def rand_sorted(rng, lo, hi, n, den=997):
    while True:
        v = sorted(rand_frac(rng, lo, hi, den) for _ in range(n))
        if all(v[i] < v[i + 1] for i in range(n - 1)):
            return v


# ----------------------------------------------------------------------------------------------
# A: definitions
# ----------------------------------------------------------------------------------------------

def section_A(rng):
    qmax = 27
    P = pieces_by_integration(qmax)
    bad = 0
    n = 0
    for q in range(2, qmax + 1):
        for _ in range(12):
            x = rand_frac(rng, 0, q, 10007)
            j = x.numerator // x.denominator
            if peval(P[q][j], x) != M(q, x):
                bad += 1
            n += 1
        for j in range(0, q + 1):   # continuity at the knots, and values at knots
            left = peval(P[q][j - 1], Fr(j)) if j - 1 in P[q] else Fr(0)
            right = peval(P[q][j], Fr(j)) if j in P[q] else Fr(0)
            if q >= 2 and (left != right or right != M(q, j)):
                bad += 1
            n += 1
    check('A1', bad == 0, 'pieces by repeated integration = truncated powers, q <= %d (%d comparisons, %d bad)'
          % (qmax, n, bad))
    bad = 0
    n = 0
    jumps = 0
    for q in range(3, qmax + 1):
        for j in range(1, q):
            for k in range(0, q - 1):
                l = peval(pder(P[q][j - 1], k), Fr(j))
                r = peval(pder(P[q][j], k), Fr(j))
                if l != r or l != Mder(q, k, j):
                    bad += 1
                n += 1
            l = peval(pder(P[q][j - 1], q - 1), Fr(j))
            r = peval(pder(P[q][j], q - 1), Fr(j))
            if l != r:
                jumps += 1
    check('A2', bad == 0 and jumps == sum(q - 1 for q in range(3, qmax + 1)),
          'derivatives of order <= q-2 agree from both sides at every knot and equal the '
          'truncated-power formula (%d cases, %d bad); order q-1 jumps at every knot (%d jumps)'
          % (n, bad, jumps))
    # H by the integer path equals H by Fractions (independent elimination and formula)
    bad = 0
    n = 0
    for (mu, b) in [(4, 8), (5, 7), (6, 8), (7, 11)]:
        for n0 in range(2, mu):
            N = mu - n0
            cs = cells(b, n0, N)
            for _ in range(6):
                c = cs[rng.randrange(len(cs))]
                x = point_in_cell(c, rng)
                if H_value(mu, b, n0, x) != H_frac(mu, b, n0, x):
                    bad += 1
                n += 1
    check('A3', bad == 0, 'H by integer Bareiss = H by Fraction elimination (%d points, %d bad)' % (n, bad))
    return P


# ----------------------------------------------------------------------------------------------
# P: polynomiality per cell
# ----------------------------------------------------------------------------------------------

def section_P(rng, P):
    bad = 0
    n = 0
    for (mu, b) in [(4, 8), (5, 7), (6, 8)]:
        qs = [b + 1 + i for i in range(mu - 1)]
        for n0 in range(2, mu):
            N = mu - n0
            F = [[Mder(q, k, b) for k in range(n0 - 1)] for q in qs]
            for c in cells(b, n0, N):
                for _ in range(2):
                    x = point_in_cell(c, rng)
                    # piece polynomial on the cell, evaluated at x
                    rows = [F[i] + [peval(P[q][c[r]], x[r]) if c[r] in P[q] else Fr(0) for r in range(N)]
                            for i, q in enumerate(qs)]
                    if det_frac(rows) != H_value(mu, b, n0, x):
                        bad += 1
                    n += 1
    check('P1', bad == 0, 'on every cell of D (items of (4,8), (5,7), (6,8)), H equals the polynomial '
          'det[F | P^{c_1}(x_1) .. P^{c_N}(x_N)] built from the pieces (%d points, %d bad)' % (n, bad))
    # the cell decomposition: random points of D (rejection sampling) fall in exactly one listed cell
    bad = 0
    n = 0
    for (mu, b) in [(5, 7), (7, 11)]:
        for n0 in range(2, mu):
            N = mu - n0
            cs = set(cells(b, n0, N))
            if len(cs) != len(cells(b, n0, N)):
                bad += 1
            got = 0
            while got < 40:
                x = sorted(rand_frac(rng, b, b + mu - 1, 9973) for _ in range(N))
                if not in_D(b, n0, x):
                    continue
                got += 1
                n += 1
                c = tuple(xx.numerator // xx.denominator for xx in x)
                if c not in cs:
                    bad += 1
            for c in cs:   # chosen points are interior points of their cell and lie in D
                x = point_in_cell(c, rng)
                n += 1
                if not in_D(b, n0, x) or tuple(xx.numerator // xx.denominator for xx in x) != c:
                    bad += 1
    check('P2', bad == 0, 'cells of D are distinct, cover random points of D, and the chosen rational '
          'points lie in D and in their own cell (%d tests, %d bad)' % (n, bad))


# ----------------------------------------------------------------------------------------------
# B: confluent limit
# ----------------------------------------------------------------------------------------------

def left_piece_in_h(q, a, y):
    """P_q(a + h y) as a polynomial in h, P_q = piece of M_q on [a-1, a]"""
    co = [Fr(0)] * q
    for l in range(0, min(a - 1, q) + 1):
        base = a - l
        for k in range(q):
            co[k] += (-1) ** l * comb(q, l) * comb(q - 1, k) * base ** (q - 1 - k) * Fr(y) ** k
    return trim([c / factorial(q - 1) for c in co])


def vandermonde(y):
    v = Fr(1)
    for i in range(len(y)):
        for j in range(i + 1, len(y)):
            v *= (y[j] - y[i])
    return v


def confluent_poly(m, a, n0, x, y):
    """D(h) = det[P(a + h y_1), ..., P(a + h y_n), U_1(x_1..x_N)], U_1 = (M_{a+1}, .., M_{a+m-1})"""
    qs = [a + 1 + i for i in range(m - 1)]
    rows = []
    for q in qs:
        rows.append([left_piece_in_h(q, a, yt) for yt in y] + [trim([M(q, xr)]) for xr in x])
    return det_poly(rows)


def section_B(rng, pairs, per_pair):
    stats = dict(cases=0, low_bad=0, coef_bad=0, dir_bad=0, direct_bad=0, Hneg=0, Dneg=0, Hzero=0)
    for (m, a) in pairs:
        for t in range(per_pair):
            n0 = 1 + (t % (m - 1))           # n0 = 1..m-1, cluster of n = n0-1 points
            n = n0 - 1
            N = m - n0
            cs = cells(a, n0, N)
            c = cs[rng.randrange(len(cs))]
            x = point_in_cell(c, rng)
            assert in_D(a, n0, x)
            Hx = H_value(m, a, n0, x)
            if Hx < 0:
                stats['Hneg'] += 1
            if Hx == 0:
                stats['Hzero'] += 1
            e0 = n * (n - 1) // 2
            fk = 1
            for k in range(n):
                fk *= factorial(k)
            Qconst = []
            for trial in range(2):          # two directions y
                tau = sorted({Fr(rng.randint(1, 400), 401) for _ in range(n)}, reverse=True)
                while len(tau) < n:
                    tau = sorted({Fr(rng.randint(1, 400), 401) for _ in range(n)}, reverse=True)
                y = [-tt for tt in tau]     # increasing
                Dh = confluent_poly(m, a, n0, x, y)
                low = [Dh[k] if k < len(Dh) else 0 for k in range(e0)]
                if any(v != 0 for v in low):
                    stats['low_bad'] += 1
                ce = Dh[e0] if e0 < len(Dh) else Fr(0)
                Vy = vandermonde(y)
                if ce != Vy * Hx / fk:
                    stats['coef_bad'] += 1
                Qconst.append(ce / Vy)
                # direct evaluation at one small h0 with a + h0 y in (a-1, a)
                h0 = Fr(1, 3) / tau[0] if n else Fr(1, 3)
                pts = [a + h0 * yt for yt in y] + list(x)
                Kd = K_value(m - 1, a + 1, pts)
                if Kd != peval(Dh, h0):
                    stats['direct_bad'] += 1
                if Kd < 0:
                    stats['Dneg'] += 1
                stats['cases'] += 1
            if not (Qconst[0] == Qconst[1] == Hx / fk):
                stats['dir_bad'] += 1
    ok = (stats['low_bad'] == stats['coef_bad'] == stats['dir_bad'] == stats['direct_bad'] == 0
          and stats['Hneg'] == 0 and stats['Dneg'] == 0)
    check('B1', ok, 'confluent limit on %s: %s' % (pairs, stats))


# ----------------------------------------------------------------------------------------------
# C: the (C_ae) gate
# ----------------------------------------------------------------------------------------------

def cae_item(mu, b, n0, seed, extra, max_tries=8, record=None, Fneg=False, Fdup=False):
    """returns dict with counts; record (list) receives (cell, point, sign) per cell"""
    N = mu - n0
    rng = random.Random(seed)
    cs = cells(b, n0, N)
    st = dict(cells=len(cs), first_try_pos=0, zero_hits=0, neg=0, unresolved=0,
              extra_points=0, extra_neg=0, extra_zero=0)
    qs = [b + 1 + i for i in range(mu - 1)]

    def ev(x):
        if not (Fneg or Fdup):
            d, _ = H_int(mu, b, n0, x)
            return sgn(d)
        orders = list(range(n0 - 1))
        if Fdup and len(orders) >= 1:
            orders = orders[:-1] + [orders[0]]
        rows, _ = int_rows(qs, b, orders, [Fr(v) for v in x])
        if Fneg:
            for r in rows:
                r[0] = -r[0]
        return sgn(det_int(rows))

    for c in cs:
        found = None
        for t in range(max_tries):
            x = point_in_cell(c, rng)
            s = ev(x)
            if s > 0:
                found = x
                if t == 0:
                    st['first_try_pos'] += 1
                break
            if s == 0:
                st['zero_hits'] += 1
                continue
            st['neg'] += 1
            found = None
            break
        if found is None and st['neg'] == 0:
            st['unresolved'] += 1
        if record is not None and found is not None:
            record.append([list(c), [str(v) for v in found]])
        for _ in range(extra):
            x = point_in_cell(c, rng)
            s = ev(x)
            st['extra_points'] += 1
            if s < 0:
                st['extra_neg'] += 1
            elif s == 0:
                st['extra_zero'] += 1
    st['pass'] = (st['neg'] == 0 and st['unresolved'] == 0 and st['extra_neg'] == 0)
    return st


def section_C(chains, extra, points_json=None):
    results = {}
    allrec = {}
    for (m, a) in chains:
        t0 = time.time()
        tot = dict(items=0, cells=0, zero_hits=0, neg=0, unresolved=0, extra_points=0, extra_neg=0,
                   extra_zero=0)
        rec_chain = {}
        for (mu, b, n0) in chain_items(m, a):
            rec = []
            st = cae_item(mu, b, n0, seed=1000003 * mu + 1009 * b + n0, extra=extra, record=rec)
            rec_chain['%d,%d,%d' % (mu, b, n0)] = rec
            results[(m, a, mu, b, n0)] = st
            tot['items'] += 1
            for k in ('cells', 'zero_hits', 'neg', 'unresolved', 'extra_points', 'extra_neg', 'extra_zero'):
                tot[k] += st[k]
            check('C(%d,%d) H^(%d,%d)_%d' % (m, a, mu, b, n0 - 1), st['pass'],
                  'N=%d cells=%d first-try>0=%d exact-zero hits=%d neg=%d unresolved=%d | extra points=%d '
                  '(neg %d, zero %d)' % (mu - n0, st['cells'], st['first_try_pos'], st['zero_hits'], st['neg'],
                                       st['unresolved'], st['extra_points'], st['extra_neg'],
                                       st['extra_zero']))
        dt = time.time() - t0
        check('C(%d,%d) total' % (m, a), tot['neg'] == 0 and tot['unresolved'] == 0 and tot['extra_neg'] == 0,
              '%s  [%.1f s]' % (tot, dt))
        allrec['%d,%d' % (m, a)] = rec_chain
    if points_json:
        blob = json.dumps(allrec, sort_keys=True, separators=(',', ':'))
        with open(points_json, 'w') as f:
            f.write(blob)
        print('wrote %s (sha256 %s)' % (os.path.relpath(points_json, HERE), hashlib.sha256(blob.encode()).hexdigest()))
    return results


# ----------------------------------------------------------------------------------------------
# D: consistency with the order7plus census
# ----------------------------------------------------------------------------------------------

CHAIN_FILES = {
    (5, 7): ['chain_m5_a7.json'],
    (6, 8): ['chain_m6_a8.json'],
    (7, 11): ['chain_m7_a11.json'],
    (8, 13): ['chain_m8_a13.json'],
    (9, 15): ['chain_m9_a15_leafc.json', 'leafc_m9_a15_F.json'],
    (10, 17): ['chain_m10_a17_leafc.json', 'leafc_m10_a17_P_part10-4.json', 'leafc_m10_a17_P_part9-3.json',
               'leafc_m10_a17_F_Nle5.json'],
    (6, 7): ['chain_m6_a7.json'],
}


def section_D(chains, cres):
    for (m, a) in chains:
        files = CHAIN_FILES.get((m, a), [])
        if not files:
            continue
        seen = {}
        bad = []
        for fn in files:
            path = os.path.join(CERTS, fn)
            if not os.path.exists(path):
                bad.append('missing ' + fn)
                continue
            d = json.load(open(path))
            for it in d.get('items', []):
                if it.get('item') != 'C':
                    continue
                key = (it['mu'], it['b'], it['n0'])
                if it.get('not_attempted'):
                    seen.setdefault(key, set()).add(fn + ':not_attempted')
                    continue
                tops = set(tuple(t) for t in it.get('tops', []))
                mine = set(cells(it['b'], it['n0'], it['mu'] - it['n0']))
                if tops != mine:
                    bad.append('%s %s tops != cells' % (fn, key))
                negs = it.get('stats', {}).get('neg', 0)
                lr = it.get('leaf_results')
                if lr:
                    negs += sum(x.get('neg', 0) for x in lr)
                if not it.get('pass') or negs:
                    bad.append('%s %s census not passing' % (fn, key))
                seen.setdefault(key, set()).add(fn)
        census_items = sorted(k for k in seen if any(':not_attempted' not in v for v in seen[k]))
        not_att = sorted(k for k in seen if all(':not_attempted' in v for v in seen[k]))
        # every census-passed item: our point values were > 0 (they must be, H > 0 on the cell)
        ours_pos = all(cres.get((m, a) + k, {}).get('neg', 0) == 0 for k in census_items)
        expected = [(mu, b, n0) for (mu, b, n0) in chain_items(m, a) if n0 >= 3]
        cover = sorted(set(expected) - set(census_items))
        check('D(%d,%d)' % (m, a), not bad and ours_pos,
              'census items with n0>=3 compared: %d (cells = tops in every one; all census-passed); '
              'n0>=3 items without a strict census: %s; n0=2 items (no census; strict only via G*): %d; '
              'problems: %s' % (len(census_items), cover, sum(1 for x in chain_items(m, a) if x[2] == 2),
                                bad[:5]))


# ----------------------------------------------------------------------------------------------
# H: push chains with free auxiliary points
# ----------------------------------------------------------------------------------------------

def section_H(rng, pairs, per_pair):
    st = dict(chains=0, pushes=0, id_bad=0, region_bad=0, sign_bad=0)
    for (m, a) in pairs:
        for t in range(per_pair):
            N = 1 + (t % (m - 1))
            n0 = m - N
            q = rand_sorted(rng, 0, a, n0)
            cs = cells(a, n0, N)
            x = point_in_cell(cs[rng.randrange(len(cs))], rng)
            s = q + x
            if not in_Omega_circ(m, a, s):
                st['region_bad'] += 1
                continue
            lo = max(q[-1], Fr(a - 1))
            j = rand_sorted(rng, lo, a, n0)        # free j, not of the form a - h*tau
            confs = []
            for c in range(0, n0 + 1):
                confs.append(q[c:] + j[:c] + x)
            # last configuration: the cluster; K there must be >= 0 for the chain (here > 0)
            last = K_value(m, a, confs[n0])
            ok_chain = last >= 0
            for c in range(n0, 0, -1):
                cur = confs[c - 1]
                below = q[c - 1:] + j[:c - 1]
                i_pt = below[0]
                jj = j[c - 1]
                l_pt = x[0]
                omega = below[1:] + x[1:]
                r1 = K_value(m, a, sorted(omega + [i_pt, l_pt]))
                r2 = K_value(m - 1, a + 1, sorted(omega + [jj]))
                r3 = K_value(m, a, sorted(omega + [i_pt, jj]))
                r4 = K_value(m - 1, a + 1, sorted(omega + [l_pt]))
                r5 = K_value(m, a, sorted(omega + [jj, l_pt]))
                r6 = K_value(m - 1, a + 1, sorted(omega + [i_pt]))
                st['pushes'] += 1
                if sorted(omega + [i_pt, l_pt]) != cur or sorted(omega + [jj, l_pt]) != confs[c]:
                    st['region_bad'] += 1
                for (mu_, b_, conf) in [(m - 1, a + 1, sorted(omega + [jj])), (m, a, sorted(omega + [i_pt, jj])),
                                        (m - 1, a + 1, sorted(omega + [l_pt])), (m, a, confs[c]),
                                        (m - 1, a + 1, sorted(omega + [i_pt]))]:
                    if not in_Omega_circ(mu_, b_, conf):
                        st['region_bad'] += 1
                if r1 * r2 != r3 * r4 + r5 * r6:
                    st['id_bad'] += 1
                if not (r2 > 0 and r3 > 0 and r4 > 0 and r6 >= 0 and r5 >= 0 and r1 > 0):
                    st['sign_bad'] += 1
            if not ok_chain:
                st['sign_bad'] += 1
            st['chains'] += 1
    check('H1', st['id_bad'] == 0 and st['region_bad'] == 0 and st['sign_bad'] == 0,
          'push chains with free auxiliary points on %s: %s' % (pairs, st))


# ----------------------------------------------------------------------------------------------
# G: controls
# ----------------------------------------------------------------------------------------------

def wronskian(a, k, x):
    rows = [[Mder(a + i, r, x) for i in range(k)] for r in range(k)]
    return det_frac(rows)


def section_G1():
    W = [wronskian(7, 6, Fr(57, 32)), wronskian(7, 6, Fr(7, 4))]
    check('G1a', W[0] < 0 and W[1] < 0,
          '(A) fails for the chain (6,7): W_6 of ECT(6,7) at 57/32 and 7/4 = %s, %s (both < 0)'
          % (W[0], W[1]))
    wit = json.load(open(WITNESSES))
    vals = []
    for w in wit:
        if w['m'] == 6 and w['a'] == 7:
            s = [Fr(v) for v in w['s']]
            v = K_value(6, 7, s)
            vals.append((v, v == Fr(w['K']), in_Omega(6, 7, s)))
    check('G1b', bool(vals) and all(v < 0 and eq and om for (v, eq, om) in vals),
          'recorded witnesses of K_{6,7} < 0 recomputed: %d, all < 0, equal to the record, inside Omega_{6,7}'
          % len(vals))
    res = section_C([(6, 7)], extra=0)
    allpass = all(st['pass'] for k, st in res.items())
    d = json.load(open(os.path.join(CERTS, 'chain_m6_a7.json')))
    lower = {(it['mu'], it['b']): it['pass'] for it in d['summary'] if it['item'] == 'ECT'}
    low_ok = all(lower.get((mu, 13 - mu)) is True for mu in range(2, 6)) and lower.get((6, 7)) is False
    cstrict = all(it['pass'] for it in d['summary'] if it['item'] == 'C')
    check('G1c', allpass and low_ok and cstrict,
          'chain (6,7): the certificate chain_m6_a7.json records ECT(mu,13-mu) passing for mu = 2..5 and '
          'failing for mu = 6, and every strict (C) item passing; so G*(5,8) holds by GLUING Cor. 5.1, hence '
          '(B_ae) for (6,7). Every (C_ae) item of the chain passes the one-point gate here. Yet K_{6,7} < 0 '
          '(G1b): hypothesis (A) of Theorem G_ae cannot be dropped')


def section_G2(rng, pairs, pts_per_cell=1):
    found_any = False
    for (m, a) in pairs:
        negs = []
        nev = 0
        wit = json.load(open(WITNESSES))
        low_neg = [w for w in wit if w['m'] == m - 1 and w['a'] == a + 1]
        low_vals = [K_value(m - 1, a + 1, [Fr(v) for v in w['s']]) for w in low_neg]
        for n0 in range(1, m):
            N = m - n0
            for c in cells(a, n0, N):
                for _ in range(pts_per_cell):
                    x = point_in_cell(c, rng)
                    nev += 1
                    if sgn(H_int(m, a, n0, x)[0]) < 0:
                        negs.append((n0, x))
                        break
                if len(negs) >= 3:
                    break
        print('  G2 search (m,a)=(%d,%d), a >= m+1: lower kernel K_{%d,%d} has %d recorded negative values '
              '(recomputed < 0: %s); H^(%d,%d)_{n0-1} evaluated at %d points (one per cell, all n0): '
              'negative at %d' % (m, a, m - 1, a + 1, len(low_vals), all(v < 0 for v in low_vals), m, a, nev,
                                  len(negs)))
        for (n0, x) in negs[:2]:
            n = n0 - 1
            Hx = H_value(m, a, n0, x)
            y = [Fr(-(n - t), 1) / n for t in range(n)] if n else []   # -1, -(n-1)/n, ..., -1/n
            Dh = confluent_poly(m, a, n0, x, y) if n else [Fr(1)]
            e0 = n * (n - 1) // 2
            # find h0 = 2^-t with D(h0) < 0, then evaluate the lower kernel directly
            h0 = None
            for t in range(1, 40):
                hh = Fr(1, 2 ** t)
                if peval(Dh, hh) < 0:
                    h0 = hh
                    break
            if n == 0:
                pts = list(x)
                Kd = K_value(m - 1, a + 1, pts)
                okp = Kd < 0 and in_Omega(m - 1, a + 1, pts)
            else:
                pts = [a + h0 * yt for yt in y] + list(x) if h0 is not None else None
                Kd = K_value(m - 1, a + 1, pts) if pts else None
                okp = pts is not None and Kd < 0 and in_Omega(m - 1, a + 1, pts) and Kd == peval(Dh, h0)
            lead = Dh[e0] if e0 < len(Dh) else Fr(0)
            check('G2 (%d,%d) n0=%d' % (m, a, n0), Hx < 0 and lead < 0 and okp,
                  'H^(%d,%d)_%d(x) < 0 exactly at x = %s, y = %s; the h^%d coefficient of '
                  'D(h) = K_{%d,%d}(a + h y, x) is < 0; at h0 = %s the lower kernel value is %s (exact sign), '
                  'and the point lies in Omega_{%d,%d}. So the confluent limit turns a negative H into a '
                  'negative value of the lower kernel (Lemma 3.2, contrapositive)'
                  % (m, a, n0 - 1, [str(v) for v in x], [str(v) for v in y], e0, m - 1, a + 1, h0,
                     ('< 0' if (Kd is not None and Kd < 0) else str(Kd)), m - 1, a + 1))
            found_any = True
    if not found_any:
        print('  G2: no negative H found on the pairs searched. This is not a failure: Lemma 3.2 only says that '
              'H < 0 would force negative values of the lower kernel, not conversely')


def section_G3():
    st1 = cae_item(5, 7, 4, seed=11, extra=0, Fdup=True)
    check('G3a', (not st1['pass']) and st1['unresolved'] == st1['cells'],
          'synthetic H == 0 (duplicated derivative column, item (5,7,n0=4)): every cell unresolved '
          '-> item rejected (%s)' % st1)
    st2 = cae_item(5, 7, 4, seed=12, extra=0, Fneg=True)
    check('G3b', (not st2['pass']) and st2['neg'] > 0,
          'synthetic sign flip (first derivative column negated, item (5,7,n0=4)): negative values '
          'detected -> item rejected (%s)' % st2)


# ----------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chains', nargs='*', default=['5,7', '6,8', '7,11', '8,13', '9,15'])
    ap.add_argument('--extra', type=int, default=2, help='extra points per cell, each required >= 0 (default 2)')
    ap.add_argument('--only', default='', help='comma list of sections, e.g. C or A,B')
    ap.add_argument('--points-json', default='')
    ap.add_argument('--seed', type=int, default=20261215)
    args = ap.parse_args()
    chains = [tuple(int(v) for v in c.split(',')) for c in args.chains]
    only = set(s for s in args.only.split(',') if s)
    rng = random.Random(args.seed)
    t0 = time.time()
    print('ae_checks.py  seed=%d  chains=%s  only=%s' % (args.seed, chains, sorted(only) or 'all'))
    want = (lambda s: (not only) or s in only)
    P = None
    if want('A'):
        P = section_A(rng)
    if want('P'):
        if P is None:
            P = pieces_by_integration(16)
        section_P(rng, P)
    if want('B'):
        section_B(rng, [(4, 8), (5, 7), (6, 8), (7, 11)], per_pair=12)
        section_B(rng, [(8, 13)], per_pair=7)
    cres = {}
    if want('C'):
        for ch in chains:
            cres.update(section_C([ch], extra=args.extra, points_json=None))
        if args.points_json:
            pj = args.points_json if os.path.isabs(args.points_json) else os.path.join(HERE, args.points_json)
            print('-- re-running the one-point gate (extra=0) to record the points in %s' % args.points_json)
            section_C(chains, extra=0, points_json=pj)
    if want('D'):
        section_D(chains, cres)
    if want('H'):
        section_H(rng, [(5, 7), (6, 8)], per_pair=30)
        section_H(rng, [(7, 11)], per_pair=8)
    if want('G'):
        section_G1()
        section_G2(rng, [(8, 9)], pts_per_cell=3)
        section_G3()
    print('checks: %d, failures: %d, time %.1f s' % (NCHECK[0], len(FAILS), time.time() - t0))
    print('AE CHECKS: ' + ('ALL PASS' if not FAILS else 'FAIL ' + ','.join(FAILS)))
    return 0 if not FAILS else 1


if __name__ == '__main__':
    sys.exit(main())
