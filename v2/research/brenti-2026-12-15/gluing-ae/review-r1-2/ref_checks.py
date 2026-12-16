#!/usr/bin/env python3
"""Referee checks (lens 2: analysis and algebra) for gluing-ae/GLUING-AE.md.

Written from the definitions of GLUING.md section 1, without reading the author's check scripts:
  M_1 = 1_[0,1),  M_{q+1}(x) = int_{x-1}^{x} M_q(t) dt,
  K_{mu,b}(s) = det[M_{b+i}(s_l)],  U_1 = (M_{b+1},...,M_{b+mu-1}),
  H^{(mu,b)}_{n0-1}(x) = det[U_1(b), U_1'(b), ..., U_1^{(n0-2)}(b), U_1(x_1), ..., U_1(x_N)],
  D^{(mu,b)}_{n0} = {b < x_1 < ... < x_N, x_r not integer, x_r < b+n0+r-1}.
Stdlib only.  Exact int / fractions.Fraction arithmetic; no floating point anywhere.

Usage: python3 -I -B ref_checks.py SECTION [SECTION ...]
Sections: A cells confluent census7 census gate67 gate replay misc
"""
import sys, json, random, itertools, time, os
from fractions import Fraction as Fr
from math import comb, factorial, gcd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.normpath(os.path.join(HERE, '..', '..'))      # brenti-2026-12-15
FAILS = []
COUNTS = {}


def rep(tag, ok, msg):
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {msg}", flush=True)
    if not ok:
        FAILS.append(tag)


# ---------------------------------------------------------------- polynomials (low -> high)
def trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def padd(p, q):
    n = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def pscale(p, c):
    return trim([c * a for a in p])


def peval(p, x):
    r = Fr(0)
    for a in reversed(p):
        r = r * x + a
    return r


def pder(p, k=1):
    for _ in range(k):
        p = trim([i * p[i] for i in range(1, len(p))] or [Fr(0)])
    return p


def pint(p):
    return trim([Fr(0)] + [Fr(p[i]) / (i + 1) for i in range(len(p))])


def pshift(p, s):
    """coefficients of x -> p(x+s)"""
    r = [Fr(0)]
    for a in reversed(p):
        # r = r*(x+s) + a
        nr = [Fr(0)] * (len(r) + 1)
        for i, c in enumerate(r):
            nr[i + 1] += c
            nr[i] += c * s
        nr[0] += a
        r = trim(nr)
    return r


# ---------------------------------------------------------------- B-spline pieces from the definition
MAXQ = 30
PIECE = {1: {0: [Fr(1)]}}          # PIECE[q][j] = polynomial equal to M_q on [j, j+1]; absent j -> 0
for q in range(1, MAXQ):
    A = {j: pint(PIECE[q][j]) for j in PIECE[q]}
    new = {}
    for j in range(0, q + 1):
        # x in [j, j+1]:  int_{x-1}^{j} P_{q,j-1}(t) dt + int_{j}^{x} P_{q,j}(t) dt
        poly = [Fr(0)]
        if (j - 1) in A:
            poly = padd(poly, [peval(A[j - 1], Fr(j))])
            poly = padd(poly, pscale(pshift(A[j - 1], Fr(-1)), Fr(-1)))
        if j in A:
            poly = padd(poly, A[j])
            poly = padd(poly, [-peval(A[j], Fr(j))])
        new[j] = poly
    PIECE[q + 1] = new


def piece(q, j):
    return PIECE[q].get(j, [Fr(0)])


def M_pc(q, x):
    """M_q(x) from the pieces (x Fraction); uses the piece [floor x, floor x + 1]."""
    j = x.numerator // x.denominator
    return peval(piece(q, j), x)


def M_tp(q, x):
    """truncated-power formula, q >= 2: M_q(x) = sum_i (-1)^i C(q,i) (x-i)_+^{q-1}/(q-1)!"""
    s = Fr(0)
    for i in range(q + 1):
        t = x - i
        if t > 0:
            s += (-1) ** i * comb(q, i) * t ** (q - 1)
    return s / factorial(q - 1)


def Mder_tp(q, k, x):
    """k-th derivative of M_q at x via truncated powers, valid for k <= q-2 (two-sided, M_q in C^{q-2})."""
    assert k <= q - 2
    e = q - 1 - k
    s = Fr(0)
    for i in range(q + 1):
        t = x - i
        if t > 0:
            s += (-1) ** i * comb(q, i) * t ** e
    return s / factorial(e)


# ---------------------------------------------------------------- determinants
def det_fr(M):
    A = [[Fr(v) for v in row] for row in M]
    n = len(A)
    sign = 1
    d = Fr(1)
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None:
            return Fr(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            sign = -sign
        piv = A[c][c]
        d *= piv
        for r in range(c + 1, n):
            f = A[r][c] / piv
            if f:
                Ar, Ac = A[r], A[c]
                for k in range(c + 1, n):
                    Ar[k] -= f * Ac[k]
    return sign * d


def det_int(M):
    """Bareiss, exact integers."""
    A = [list(r) for r in M]
    n = len(A)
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
        Ak = A[k]
        for i in range(k + 1, n):
            Ai = A[i]
            aik = Ai[k]
            for j in range(k + 1, n):
                Ai[j] = (Ai[j] * akk - aik * Ak[j]) // prev
        prev = akk
    return sign * A[n - 1][n - 1]


# ---------------------------------------------------------------- H and its cells
def H_matrix_fr(mu, b, n0, x):
    rows = []
    for i in range(mu - 1):
        q = b + 1 + i
        row = [Mder_tp(q, k, Fr(b)) for k in range(n0 - 1)] + [M_tp(q, xr) for xr in x]
        rows.append(row)
    return rows


def H_fr(mu, b, n0, x):
    return det_fr(H_matrix_fr(mu, b, n0, x))


def H_int_sign(mu, b, n0, x):
    """Same determinant after positive row scaling to integers: row i (order q) times (q-1)! L^(q-1)."""
    L = 1
    for xr in x:
        L = L * xr.denominator // gcd(L, xr.denominator)
    us = [int(xr * L) for xr in x]
    rows = []
    for i in range(mu - 1):
        q = b + 1 + i
        row = []
        for k in range(n0 - 1):
            e = q - 1 - k
            s = 0
            for ii in range(q + 1):
                t = b - ii
                if t > 0:
                    s += (-1) ** ii * comb(q, ii) * t ** e
            row.append(s * (factorial(q - 1) // factorial(e)) * L ** (q - 1))
        for u in us:
            s = 0
            for ii in range(q + 1):
                t = u - ii * L
                if t > 0:
                    s += (-1) ** ii * comb(q, ii) * t ** (q - 1)
            row.append(s)
        rows.append(row)
    return det_int(rows)


def Hhat_fr(mu, b, n0, c, x):
    """cell polynomial: derivative columns at b (left piece), value columns from the piece of index c_r."""
    rows = []
    for i in range(mu - 1):
        q = b + 1 + i
        P = piece(q, b - 1)
        row = [peval(pder(P, k), Fr(b)) for k in range(n0 - 1)]
        row += [peval(piece(q, cr), xr) for cr, xr in zip(c, x)]
        rows.append(row)
    return det_fr(rows)


def cells(b, n0, N):
    """the set script-C of Lemma 3.3, enumerated directly from its definition"""
    out = []
    for c in itertools.combinations_with_replacement(range(b, b + n0 + N), N):
        if all(c[r - 1] <= b + n0 + r - 2 for r in range(1, N + 1)):
            out.append(tuple(c))
    return out


def in_D(b, n0, x):
    N = len(x)
    if not (b < x[0]):
        return False
    for r in range(1, N + 1):
        xr = x[r - 1]
        if xr.denominator == 1:
            return False
        if not (xr < b + n0 + r - 1):
            return False
        if r < N and not (xr < x[r]):
            return False
    return True


def in_cell(c, x):
    for r in range(len(x)):
        if not (c[r] < x[r] < c[r] + 1):
            return False
        if r + 1 < len(x) and c[r] == c[r + 1] and not (x[r] < x[r + 1]):
            return False
    return True


def point_in_cell(c, rng, R=1013):
    """random rational point of C_c with denominator R: inside a group of size g, g distinct sorted t/R."""
    x = []
    r = 0
    N = len(c)
    while r < N:
        g = 1
        while r + g < N and c[r + g] == c[r]:
            g += 1
        ts = sorted(rng.sample(range(1, R), g))
        x += [Fr(c[r]) + Fr(t, R) for t in ts]
        r += g
    return x


def chain_items(m, a):
    """Corollary 5.1 (a.e.): stages mu = 3..m, b = a+m-mu, 2 <= n0 <= mu-1"""
    out = []
    for mu in range(3, m + 1):
        b = a + m - mu
        for n0 in range(2, mu):
            out.append((mu, b, n0, mu - n0))
    return out


# ================================================================ section A: B-splines, smoothness at knots
def sec_A():
    rng = random.Random(101)
    bad = 0
    cnt = 0
    for q in range(2, 28):
        for j in range(q):
            for _ in range(3):
                x = Fr(j) + Fr(rng.randrange(1, 997), 997)
                cnt += 1
                if M_pc(q, x) != M_tp(q, x):
                    bad += 1
        # outside the support the pieces must vanish
        if any(piece(q, j) != [0] for j in (-1, q)):
            bad += 1
    rep('A1 pieces(definition) = truncated powers', bad == 0, f'{cnt} comparisons, q = 2..27, bad = {bad}')
    bad = 0
    cnt = 0
    jumps = 0
    for q in range(2, 28):
        for j in range(0, q + 1):
            L, R = piece(q, j - 1), piece(q, j)
            for k in range(0, q):
                lv, rv = peval(pder(L, k), Fr(j)), peval(pder(R, k), Fr(j))
                if k <= q - 2:
                    cnt += 1
                    if lv != rv or lv != Mder_tp(q, k, Fr(j)):
                        bad += 1
                else:   # k = q-1: the jump of order q-1 at every knot 0..q
                    if lv == rv:
                        bad += 1
                    else:
                        jumps += 1
    rep('A2 smoothness: derivatives of order <= q-2 agree at every knot (and = truncated-power formula); order q-1 jumps',
        bad == 0, f'{cnt} matches, {jumps} jumps, bad = {bad}')
    # the knot a for U_1 = (M_{a+1},...): left Taylor coefficient of order a of M_{a+1} differs from the right one
    bad = 0
    for a in range(3, 20):
        q = a + 1
        L, R = piece(q, a - 1), piece(q, a)
        if peval(pder(L, a), Fr(a)) == peval(pder(R, a), Fr(a)):
            bad += 1
        for k in range(a):   # orders <= a-1 = q-2 agree
            if peval(pder(L, k), Fr(a)) != peval(pder(R, k), Fr(a)):
                bad += 1
    rep('A3 M_{a+1} at the knot a: orders <= a-1 two-sided, order a jumps (so H uses only k <= n0-2 <= a-4)', bad == 0,
        f'a = 3..19, bad = {bad}')
    # integer route = Fraction route for H
    rng = random.Random(7)
    bad = 0
    cnt = 0
    for (mu, b) in [(4, 8), (5, 7), (6, 8), (7, 11)]:
        for n0 in range(1, mu):
            N = mu - n0
            cs = cells(b, n0, N)
            for c in rng.sample(cs, min(6, len(cs))):
                x = point_in_cell(c, rng)
                h1 = H_fr(mu, b, n0, x)
                h2 = H_int_sign(mu, b, n0, x)
                cnt += 1
                if (h1 > 0) - (h1 < 0) != (h2 > 0) - (h2 < 0):
                    bad += 1
    rep('A4 sign(H) Fraction elimination = sign(H) integer Bareiss with positive row scaling', bad == 0,
        f'{cnt} points, bad = {bad}')


# ================================================================ section cells: Lemma 3.3 and the cell counts
def sec_cells():
    bad = 0
    npairs = 0
    for n0 in range(1, 11):
        for N in range(1, 11):
            if comb(n0 + 2 * N - 1, N) <= 600000:     # size of the brute-force enumeration
                npairs += 1
                k = len(cells(20, n0, N))
                f = comb(2 * N + n0 - 1, N) - comb(2 * N + n0 - 1, N - 1)
                if k != f:
                    bad += 1
                    print('   count mismatch', n0, N, k, f)
    rep('L3.3-count #C = C(2N+n0-1,N) - C(2N+n0-1,N-1)', bad == 0,
        f'{npairs} pairs (n0, N) with n0, N <= 10 and enumeration size <= 6e5 (includes all n0, N <= 7), bad = {bad}')
    # cells independent of b
    ok = all(len(cells(b, n0, N)) == len(cells(b + 5, n0, N)) for b in (7, 11) for n0 in (2, 3) for N in (1, 2, 3))
    rep('L3.3-count independent of b', ok, 'checked')
    # chain totals of section 5
    claimed = {5: 37, 6: 126, 7: 422, 8: 1422, 9: 4853, 10: 16786, 11: 58775, 12: 208000}
    tot = {}
    for m in range(5, 13):
        tot[m] = sum(comb(2 * N + n0 - 1, N) - comb(2 * N + n0 - 1, N - 1)
                     for (mu, b, n0, N) in chain_items(m, 2 * m + 1))
        nitems = len(chain_items(m, 2 * m + 1))
        print(f'   m = {m}: {nitems} (C_ae) items (C(m-1,2) = {comb(m-1, 2)}), {tot[m]} cells; file says {claimed[m]}')
    ok = all(tot[m] == claimed[m] for m in range(5, 12))
    rep('S5 cell totals m = 5..11', ok, ', '.join(f'{m}:{tot[m]}' for m in range(5, 12)))
    rep('S5 cell total m = 12 (file prints 208,000)', tot[12] == 208000, f'exact count {tot[12]}')
    COUNTS['m12'] = tot[12]
    # Lemma 3.3(b): random points of the box, those in D have floor vector in script-C; and every cell point lies in D
    rng = random.Random(33)
    bad = 0
    hits = 0
    for (mu, b) in [(5, 7), (6, 8), (7, 11), (8, 13)]:
        for n0 in range(1, mu):
            N = mu - n0
            cs = set(cells(b, n0, N))
            seen = set()
            for _ in range(3000):
                x = sorted(Fr(b) + Fr(rng.randrange(1, (mu - 1) * 211), 211) for _ in range(N))
                if in_D(b, n0, x):
                    hits += 1
                    c = tuple(xr.numerator // xr.denominator for xr in x)
                    seen.add(c)
                    if c not in cs or not in_cell(c, x):
                        bad += 1
            for c in cs:
                x = point_in_cell(c, rng)
                if not (in_D(b, n0, x) and in_cell(c, x)):
                    bad += 1
                # cells are pairwise disjoint: the floor vector of a cell point is c itself
                if tuple(xr.numerator // xr.denominator for xr in x) != c:
                    bad += 1
    rep('L3.3(b) D = disjoint union of the C_c (sampling both directions)', bad == 0, f'{hits} random points of D, bad = {bad}')
    # Lemma 3.3(c): H = Hhat_c on the cell and on its closure, including diagonal cells and integer endpoints
    rng = random.Random(34)
    bad = 0
    cnt = 0
    for (mu, b) in [(4, 8), (5, 7), (6, 8), (7, 11)]:
        for n0 in range(2, mu):
            N = mu - n0
            for c in cells(b, n0, N):
                x = point_in_cell(c, rng)
                cnt += 1
                if H_fr(mu, b, n0, x) != Hhat_fr(mu, b, n0, c, x):
                    bad += 1
                # a closure point: push one random coordinate to an endpoint of its interval (keeping weak order)
                y = list(x)
                r = rng.randrange(N)
                y[r] = Fr(c[r]) if rng.random() < 0.5 else Fr(c[r] + 1)
                y = sorted(y)
                if all(Fr(c[t]) <= y[t] <= c[t] + 1 for t in range(N)):
                    cnt += 1
                    if H_fr(mu, b, n0, y) != Hhat_fr(mu, b, n0, c, y):
                        bad += 1
    rep('L3.3(c) H = Hhat_c on every cell and at closure points (items of (4,8),(5,7),(6,8),(7,11), n0 >= 2)', bad == 0,
        f'{cnt} points, bad = {bad}')


# ================================================================ section confluent: Lemma 3.2 / Remark 3.2'
def interp_coeffs(vals):
    """values at h = 0..d of a polynomial of degree <= d -> monomial coefficients (Newton forward differences)."""
    d = len(vals) - 1
    diffs = [Fr(v) for v in vals]
    newton = []
    for k in range(d + 1):
        newton.append(diffs[0])
        diffs = [diffs[i + 1] - diffs[i] for i in range(len(diffs) - 1)]
    # sum_k newton[k] * C(h, k)
    coeffs = [Fr(0)] * (d + 1)
    basis = [Fr(1)]   # falling factorial h(h-1)...(h-k+1)
    for k in range(d + 1):
        c = newton[k] / factorial(k)
        for i, bcoef in enumerate(basis):
            coeffs[i] += c * bcoef
        # basis *= (h - k)
        nb = [Fr(0)] * (len(basis) + 1)
        for i, bcoef in enumerate(basis):
            nb[i + 1] += bcoef
            nb[i] -= k * bcoef
        basis = nb
    return coeffs


def V(y):
    v = Fr(1)
    for t in range(len(y)):
        for u in range(t + 1, len(y)):
            v *= (y[u] - y[t])
    return v


def sec_confluent():
    rng = random.Random(55)
    ncase = 0
    bad = {'low': 0, 'lead': 0, 'dir': 0, 'direct': 0, 'sign': 0, 'deriv': 0}
    for (m, a) in [(4, 8), (5, 7), (6, 8), (7, 11), (8, 13)]:
        d = a + m - 2                       # max degree of the pieces of U_1
        P = [piece(a + 1 + i, a - 1) for i in range(m - 1)]     # left pieces on [a-1, a]
        for n0 in range(2, m):
            n = n0 - 1
            N = m - n0
            # left Taylor coefficients at a = two-sided derivatives for k <= n0-2
            for i in range(m - 1):
                for k in range(n):
                    if peval(pder(P[i], k), Fr(a)) != Mder_tp(a + 1 + i, k, Fr(a)):
                        bad['deriv'] += 1
            cs = cells(a, n0, N)
            reps = 2 if m <= 7 else 1
            xs = [point_in_cell(c, rng) for c in rng.sample(cs, min(reps, len(cs)))]
            # one point of the closed set {a <= x_1 <= ...} with integer coordinates (outside D)
            xi = sorted(Fr(a + 1 + rng.randrange(0, m - 1)) + (Fr(1, 3) if t % 2 else 0) for t in range(N))
            if len(set(xi)) == N:
                xs.append(xi)
            for x in xs:
                Bcols = [[M_tp(a + 1 + i, xr) for xr in x] for i in range(m - 1)]
                H = H_fr(m, a, n0, x)
                prodk = 1
                for k in range(n):
                    prodk *= factorial(k)
                ys = [[Fr(t - n - 1) for t in range(1, n + 1)],                       # the file's direction
                      sorted(Fr(-rng.randrange(1, 400), 401) for _ in range(n))]      # a second direction
                if len(set(ys[1])) < n:
                    continue
                qvals = []
                for y in ys:
                    deg = n * d

                    def Dh(h):
                        rows = []
                        for i in range(m - 1):
                            rows.append([peval(P[i], Fr(a) + h * yt) for yt in y] + Bcols[i])
                        return det_fr(rows)
                    vals = [Dh(Fr(h)) for h in range(deg + 1)]
                    co = interp_coeffs(vals)
                    e = n * (n - 1) // 2
                    if any(co[k] != 0 for k in range(e)):
                        bad['low'] += 1
                    if co[e] != V(y) * H / prodk:
                        bad['lead'] += 1
                    qvals.append(co[e] / V(y))
                    # D(h0) equals the kernel K_{m-1,a+1} at the ordered tuple (a+h0 y, x) computed directly
                    h0 = Fr(1, 2 * n + 1) if y == ys[0] else Fr(1, 2)
                    pts = [Fr(a) + h0 * yt for yt in y] + list(x)
                    assert all(pts[i] < pts[i + 1] for i in range(len(pts) - 1)) and Fr(a - 1) < pts[0]
                    direct = det_fr([[M_tp(a + 1 + i, p) for p in pts] for i in range(m - 1)])
                    if peval(co, h0) != direct:
                        bad['direct'] += 1
                    if direct < 0 or H < 0:
                        bad['sign'] += 1
                if qvals[0] != qvals[1] or qvals[0] != H / prodk:
                    bad['dir'] += 1
                ncase += 1
    rep('L3.2/R3.2\' confluent expansion of D(h) = K_{m-1,a+1}(a+hy, x)', sum(bad.values()) == 0,
        f'{ncase} cases over (4,8),(5,7),(6,8),(7,11),(8,13), all n0 >= 2, two directions y each: '
        f'no term below h^C(n,2); h^C(n,2) coeff = V(y)H/prod k!; Q(a..a) = H/prod k! for both directions; '
        f'interpolated D(h0) = direct K_1; failures {bad}')


# ================================================================ census agreement (strict census of order7plus)
def F_columns(mu, b, n0):
    return [[Mder_tp(b + 1 + i, k, Fr(b)) for k in range(n0 - 1)] for i in range(mu - 1)]


def census_agreement(fname, m, a, own_points=True):
    path = os.path.join(BASE, 'order7plus', 'certs', fname)
    d = json.load(open(path))
    citems = [it for it in d['items'] if it.get('item') == 'C']
    expect = {(mu, b, n0, N) for (mu, b, n0, N) in chain_items(m, a) if n0 >= 3}
    got = {(it['mu'], it['b'], it['n0'], it['N']) for it in citems}
    rep(f'census {fname}: (C) item list = strict items (n0 >= 3) of Corollary 5.1 for ({m},{a})', got == expect,
        f'{len(got)} items, expected {len(expect)} (= C({m}-2,2) = {comb(m-2, 2)})')
    rng = random.Random(1000 * m + a)
    tot_minors = 0
    for it in sorted(citems, key=lambda t: (t['mu'], t['n0'])):
        mu, b, n0, N = it['mu'], it['b'], it['n0'], it['N']
        tops = sorted(tuple(c) for c in it.get('tops', []))
        mine = sorted(cells(b, n0, N))
        st = it.get('stats', {})
        tot_minors += st.get('minors', 0)
        ok_pass = it.get('pass') is True and it.get('failures', []) == []
        # F = derivative columns at b, up to a positive factor per row
        Fok = True
        if 'F' in it:
            Fc = F_columns(mu, b, n0)
            if len(it['F']) != mu - 1:
                Fok = False
            else:
                for i in range(mu - 1):
                    row = [Fr(v) for v in it['F'][i]]
                    ref = Fc[i]
                    k0 = next((k for k in range(len(ref)) if ref[k] != 0), None)
                    if k0 is None or row[k0] == 0:
                        Fok = False
                        continue
                    lam = row[k0] / ref[k0]
                    if lam <= 0 or any(row[k] != lam * ref[k] for k in range(len(ref))):
                        Fok = False
        vals_ok = True
        if own_points:
            for c in mine:
                x = point_in_cell(c, rng)
                if not H_int_sign(mu, b, n0, x) > 0:
                    vals_ok = False
        rep(f'census ({m},{a}) item H^({mu},{b})_{n0-1}, N={N}',
            tops == mine and ok_pass and Fok and vals_ok,
            f'cells {len(mine)} = tops {len(tops)}: {tops == mine}; cert pass & no failures: {ok_pass}; '
            f'F = derivative columns at b up to positive row factors: {Fok}; '
            f'our H > 0 at an own point of every cell: {vals_ok}; minors {st.get("minors")}, zero {st.get("zero_minors")}')
    return tot_minors


def sec_census7():
    tm = census_agreement('chain_m7_a11.json', 7, 11)
    rep('census (7,11) total leaf minors = 3,656,394 (ADDENDUM 3.4)', tm == 3656394, f'{tm}')


def sec_census():
    for (f, m, a, tot) in [('chain_m5_a7.json', 5, 7, None), ('chain_m6_a8.json', 6, 8, None),
                           ('chain_m8_a13.json', 8, 13, 328200627)]:
        tm = census_agreement(f, m, a)
        if tot is not None:
            rep(f'census ({m},{a}) total leaf minors = {tot}', tm == tot, f'{tm}')


# ================================================================ (6,7) control
def wronskian(fs_q, x, k):
    """W(M_{q_0},...,M_{q_{k-1}})(x), x not a knot, from the pieces: rows = derivative order, cols = function"""
    j = x.numerator // x.denominator
    return det_fr([[peval(pder(piece(q, j), r), x) for q in fs_q[:k]] for r in range(k)])


def sec_gate67():
    # ECT(6,7) fails: W_6(M_7..M_12) < 0 at 57/32 and 7/4
    qs = list(range(7, 13))
    w1 = wronskian(qs, Fr(57, 32), 6)
    w2 = wronskian(qs, Fr(7, 4), 6)
    rep('G1a W_6(M_7..M_12) < 0 at 57/32 and 7/4', w1 < 0 and w2 < 0, f'signs {(w1 > 0) - (w1 < 0)}, {(w2 > 0) - (w2 < 0)}')
    # lower Wronskians W_1..W_5 at 7/4 for information
    lw = [wronskian(qs, Fr(7, 4), k) for k in range(1, 6)]
    print('   W_1..W_5 at 7/4 signs:', [(v > 0) - (v < 0) for v in lw])
    # witness K_{6,7} < 0
    w = json.load(open(os.path.join(BASE, 'order5', 'order-kernel', 'hunter', 'witnesses_final.json')))
    e = [t for t in w if t['m'] == 6 and t['a'] == 7][0]
    s = [Fr(v) for v in e['s']]
    K = det_fr([[M_tp(7 + i, sl) for sl in s] for i in range(6)])
    inOmega = all(s[l] < s[l + 1] for l in range(5)) and s[0] > 0 and all(s[l] < 7 + l for l in range(6))
    rep('G1b K_{6,7}(witness) < 0, equals the record, witness in Omega_{6,7}', K < 0 and K == Fr(e['K']) and inOmega,
        f's = {e["s"]}')
    # certificate of the (6,7) chain: stages mu <= 5 pass, ECT(6,7) fails
    d = json.load(open(os.path.join(BASE, 'order7plus', 'certs', 'chain_m6_a7.json')))
    low_ok = all(it['pass'] for it in d['items'] if it['mu'] <= 5)
    ect6 = [it for it in d['items'] if it['mu'] == 6 and it['item'] == 'ECT']
    rep('G1c-cert chain_m6_a7.json: every item with mu <= 5 passes; ECT(6,7) recorded as failing',
        low_ok and len(ect6) == 1 and ect6[0]['pass'] is False,
        f'items mu<=5: {sum(1 for it in d["items"] if it["mu"] <= 5)}, ECT(6,7) pass = {ect6[0]["pass"] if ect6 else None}')
    # gate on the (6,7) chain with own points
    rng = random.Random(67)
    ncell = 0
    nonpos = 0
    for (mu, b, n0, N) in chain_items(6, 7):
        for c in cells(b, n0, N):
            x = point_in_cell(c, rng)
            v = H_int_sign(mu, b, n0, x)
            ncell += 1
            if not v > 0:
                nonpos += 1
    rep('G1c gate on chain (6,7), own points: H > 0 at a point of every cell', nonpos == 0,
        f'{ncell} cells, non-positive {nonpos}')


# ================================================================ the gate with own points
def gate(m, a, check_hat=False, fr_every=0, seed=None):
    rng = random.Random(seed if seed is not None else 99991 * m + a)
    t0 = time.time()
    ncell = 0
    zeros = 0
    neg = 0
    hat_bad = 0
    fr_bad = 0
    for (mu, b, n0, N) in chain_items(m, a):
        for c in cells(b, n0, N):
            tries = 0
            while True:
                x = point_in_cell(c, rng)
                assert in_D(b, n0, x) and in_cell(c, x)
                v = H_int_sign(mu, b, n0, x)
                if v != 0 or tries >= 5:
                    break
                zeros += 1
                tries += 1
            ncell += 1
            if v < 0:
                neg += 1
            if v == 0:
                neg += 1   # unresolved counts as failure
            if check_hat:
                hv = H_fr(mu, b, n0, x)
                if hv != Hhat_fr(mu, b, n0, c, x) or ((hv > 0) - (hv < 0)) != ((v > 0) - (v < 0)):
                    hat_bad += 1
            elif fr_every and ncell % fr_every == 0:
                hv = H_fr(mu, b, n0, x)
                if ((hv > 0) - (hv < 0)) != ((v > 0) - (v < 0)):
                    fr_bad += 1
    rep(f'gate ({m},{a}) own points (denominator 1013, independent seed)', neg == 0 and hat_bad == 0 and fr_bad == 0,
        f'{len(chain_items(m, a))} items, {ncell} cells, H > 0 at one point of every cell; exact zeros met {zeros}; '
        f'negative/unresolved {neg}; Hhat_c check {"on" if check_hat else "off"} bad {hat_bad}; '
        f'Fraction cross-check every {fr_every or "-"} bad {fr_bad}; {time.time() - t0:.1f} s')
    return ncell


def sec_gate():
    tot = 0
    for (m, a) in [(5, 7), (6, 8), (7, 11), (8, 13)]:
        tot += gate(m, a, check_hat=True)
    tot += gate(9, 15, fr_every=10)
    COUNTS['gate59'] = tot


def sec_gate10():
    COUNTS['gate10'] = gate(10, 17, fr_every=50)


# ================================================================ replay of the recorded points with this evaluator
def sec_replay():
    t0 = time.time()
    files = [('cae_points_m5-9.json', [(5, 7), (6, 8), (7, 11), (8, 13), (9, 15)]),
             ('cae_points_m10_a17.json', [(10, 17)])]
    for fn, chains in files:
        d = json.load(open(os.path.join(BASE, 'gluing-ae', 'checks', 'logs', fn)))
        for (m, a) in chains:
            dd = d[f'{m},{a}']
            items = sorted(tuple(int(v) for v in k.split(',')) for k in dd)
            exp = sorted((mu, b, n0) for (mu, b, n0, N) in chain_items(m, a))
            bad = 0
            n = 0
            for (mu, b, n0) in items:
                N = mu - n0
                rec = dd[f'{mu},{b},{n0}']
                cs = sorted(tuple(c) for c, _ in rec)
                if cs != sorted(cells(b, n0, N)):
                    bad += 1
                for c, xs in rec:
                    x = [Fr(v) for v in xs]
                    n += 1
                    if not (in_D(b, n0, x) and in_cell(tuple(c), x) and H_int_sign(mu, b, n0, x) > 0):
                        bad += 1
            rep(f'replay ({m},{a}) recorded points with this evaluator', items == exp and bad == 0,
                f'items = Cor 5.1 list: {items == exp}; {n} points; cells = own enumeration; in D, in cell, H > 0; bad {bad}')
    print(f'   replay time {time.time() - t0:.1f} s')


# ================================================================ misc: Lemma 2.3 identity, push identity with free j
def K(a, s):
    return det_fr([[M_tp(a + i, sl) for sl in s] for i in range(len(s))])


def in_Omega_circ(mu, b, p):
    if not (p[0] > 0 and all(p[i] < p[i + 1] for i in range(mu - 1))):
        return False
    for l in range(mu):
        if not p[l] < b + l:
            return False
        if p[l].denominator == 1 and b <= p[l] <= b + mu - 1:
            return False
    return True


def sec_misc():
    rng = random.Random(77)
    bad = 0
    cnt = 0
    for (m, a) in [(3, 5), (5, 7), (6, 8), (7, 11)]:
        for _ in range(15):
            s = sorted(Fr(rng.randrange(1, 997 * (a + m - 2)), 997) for _ in range(m - 1))
            if len(set(s)) < m - 1 or not all(s[l] < a + l for l in range(m - 1)):
                continue
            t = Fr(a + m - 2) + Fr(rng.randrange(1, 997), 997)
            cnt += 1
            if K(a, s + [t]) != M_tp(a + m - 1, t) * K(a, s) or not M_tp(a + m - 1, t) > 0:
                bad += 1
    rep('L2.3 K_{m,a}(s,t) = M_{a+m-1}(t) K_{m-1,a}(s), t in (a+m-2, a+m-1)', bad == 0, f'{cnt} cases, bad {bad}')
    # push chain with free auxiliary points (Lemmas 4.2, 4.3): identity (4.1), memberships, strata
    bad = {'id': 0, 'mem': 0, 'sign': 0}
    pushes = 0
    chains = 0
    for (m, a) in [(4, 8), (5, 7), (6, 8)]:
        for N in range(1, m):
            n0 = m - N
            for _ in range(3):
                c = rng.choice(cells(a, n0, N))
                x = point_in_cell(c, rng)
                q = sorted(Fr(rng.randrange(1, 101 * a), 101) for _ in range(n0))
                if len(set(q)) < n0 or q[-1] >= a:
                    continue
                s = q + x
                lo = max(q[-1], Fr(a - 1))
                js = sorted(lo + (Fr(a) - lo) * Fr(rng.randrange(1, 1000), 1000) for _ in range(n0))
                if len(set(js)) < n0:
                    continue
                chains += 1
                xs = list(x)
                for cc in range(1, n0 + 1):
                    sprev = q[cc - 1:] + js[:cc - 1] + xs
                    snew = q[cc:] + js[:cc] + xs
                    T2 = q[cc:] + js[:cc] + xs[1:]
                    T3 = q[cc - 1:] + js[:cc] + xs[1:]
                    T4 = q[cc:] + js[:cc - 1] + xs
                    T6 = q[cc - 1:] + js[:cc - 1] + xs[1:]
                    for tup in (sprev, snew, T2, T3, T4, T6):
                        if not all(tup[i] < tup[i + 1] for i in range(len(tup) - 1)):
                            bad['mem'] += 1
                    lhs = K(a, sprev) * K(a + 1, T2)
                    rhs = K(a, T3) * K(a + 1, T4) + K(a, snew) * K(a + 1, T6)
                    pushes += 1
                    if lhs != rhs:
                        bad['id'] += 1
                    nb = lambda tup: sum(1 for v in tup if v > a)
                    if not (in_Omega_circ(m, a, sprev) and in_Omega_circ(m, a, snew) and nb(snew) == N
                            and in_Omega_circ(m - 1, a + 1, T2) and in_Omega_circ(m - 1, a + 1, T4)
                            and in_Omega_circ(m, a, T3) and nb(T3) == N - 1):
                        bad['mem'] += 1
                    if not (K(a + 1, T2) > 0 and K(a, T3) > 0 and K(a + 1, T4) > 0 and K(a + 1, T6) >= 0
                            and K(a, sprev) > 0):
                        bad['sign'] += 1
    rep('L4.2/4.3 push identity (4.1) with free j satisfying (4.2), memberships, signs (G* pairs)', sum(bad.values()) == 0,
        f'{chains} chains, {pushes} pushes, failures {bad}')


def sec_controls():
    """the gate must be able to fail: corrupted derivative columns on the (7,11) chain"""
    rng = random.Random(4242)
    neg_items = 0
    zero_items = 0
    n_items = 0
    for (mu, b, n0, N) in chain_items(7, 11):
        if n0 < 3:
            continue
        n_items += 1
        any_neg = False
        all_zero = True
        for c in cells(b, n0, N):
            x = point_in_cell(c, rng)
            M = H_matrix_fr(mu, b, n0, x)
            Mneg = [row[:1] + [-row[1]] + row[2:] for row in M]          # U_1'(b) negated
            Mdup = [row[:1] + [row[0]] + row[2:] for row in M]           # U_1'(b) replaced by U_1(b)
            if det_fr(Mneg) < 0:
                any_neg = True
            if det_fr(Mdup) != 0:
                all_zero = False
        neg_items += any_neg
        zero_items += all_zero
    rep('controls (7,11) n0 >= 3: negated derivative column -> negative values; duplicated column -> H == 0',
        neg_items == n_items and zero_items == n_items, f'{n_items} items: rejected by sign {neg_items}, all-zero {zero_items}')


def sec_census10():
    """tops of the (10,17) strict census (25 items in the chain certificate, 2 in part files) vs own cells"""
    cdir = os.path.join(BASE, 'order7plus', 'certs')
    d = json.load(open(os.path.join(cdir, 'chain_m10_a17_leafc.json')))
    found = {}
    for it in d['items']:
        if it.get('item') == 'C' and not it.get('not_attempted'):
            found[(it['mu'], it['b'], it['n0'])] = (sorted(tuple(c) for c in it['tops']),
                                                     it['pass'] is True and it.get('failures', []) == [])
    for fn in ['leafc_m10_a17_P_part10-4.json', 'leafc_m10_a17_P_part9-3.json']:
        dd = json.load(open(os.path.join(cdir, fn)))
        for it in dd['items']:
            lr = it['leaf_results']
            mu = it.get('mu', 10 + 17 - it['b'])          # stage of the chain: b = 17 + 10 - mu
            n0 = mu - it['N']
            ok = dd['pass'] is True and all(r['pass'] and r['neg'] == 0 for r in lr)
            found[(mu, it['b'], n0)] = (sorted(tuple(r['top']) for r in lr), ok)
    strict = sorted((mu, b, n0) for (mu, b, n0, N) in chain_items(10, 17) if n0 >= 3)
    missing = [k for k in strict if k not in found]
    bad = [k for k in found if found[k][0] != sorted(cells(k[1], k[2], k[0] - k[2])) or not found[k][1]]
    rep('census (10,17): strict items with a census = all strict items except H^(10,17)_2; tops = own cells; pass, neg = 0',
        missing == [(10, 17, 3)] and not bad and len(found) == 27,
        f'{len(found)} items with census, missing {missing}, bad {bad}')


def sec_grid():
    """Lemma 3.4 remark (Schwartz-Zippel): are the recorded first points drawn from a product grid inside C_c with
    |S_r| = 1008?  Test: inside a group of size g with integer part c, the k-th point (k = 1..g) satisfies
    g (x_k - c) - (k-1) = t/1009 with 1 <= t <= 1008, i.e. S_r = {c + (k-1)/g + t/(1009 g)} (disjoint sub-intervals)."""
    bad = 0
    n = 0
    for fn in ['cae_points_m5-9.json', 'cae_points_m10_a17.json']:
        d = json.load(open(os.path.join(BASE, 'gluing-ae', 'checks', 'logs', fn)))
        for ch in d.values():
            for key, rec in ch.items():
                for c, xs in rec:
                    x = [Fr(v) for v in xs]
                    n += 1
                    r = 0
                    N = len(c)
                    while r < N:
                        g = 1
                        while r + g < N and c[r + g] == c[r]:
                            g += 1
                        for k in range(1, g + 1):
                            u = g * (x[r + k - 1] - c[r]) - (k - 1)
                            t = u * 1009
                            if not (t.denominator == 1 and 1 <= t <= 1008):
                                bad += 1
                        r += g
    rep('L3.4 remark: recorded first points lie on a product grid in C_c with |S_r| = 1008 (sub-interval per group slot)',
        bad == 0, f'{n} points, coordinates off the grid: {bad}')


SECTIONS = {'grid': sec_grid, 'controls': sec_controls, 'census10': sec_census10, 'A': sec_A, 'cells': sec_cells, 'confluent': sec_confluent, 'census7': sec_census7, 'census': sec_census,
            'gate67': sec_gate67, 'gate': sec_gate, 'gate10': sec_gate10, 'replay': sec_replay, 'misc': sec_misc}

if __name__ == '__main__':
    t0 = time.time()
    for s in sys.argv[1:]:
        print(f'== section {s}', flush=True)
        SECTIONS[s]()
    print(f'counts {COUNTS}')
    print(f'total time {time.time() - t0:.1f} s')
    print('REFEREE CHECKS: ' + ('ALL PASS' if not FAILS else 'FAILURES ' + ', '.join(FAILS)))
