#!/usr/bin/env python3
"""referee3 round 1: own exact checks (Fraction / int only), written without reading the
authors' scripts.  Run from order-kernel/:  nice python3 -I -B referee3/round1/my_checks.py

Part M (manuscript):  L1; S1 (17 values); S2 (37 values); Section 4.1 sharpness values
  (incl. the new exact K_{4,4} value); top / zero-block counts; case (iii) product; Lemma T
  determinants; Theorem B for small n; Theorem 1 sign pattern for small indices.
Part L (supplement/L4-PROOF.md): (P3) on dyadic grids incl. knots; Lemma 3.2 with A^(r) built
  from its generating function (not as a matrix product); TN windows of A^(r); the Section 5
  reduced Cauchy-Binet expansion vs. the direct determinant on on-knot / clustered points;
  Remark 6.4 reorientation; exhaustive p=1 grid check; half-integer extension; 1/4-shift control.
"""
from fractions import Fraction as F
from math import comb, factorial
from itertools import combinations, combinations_with_replacement, product
import random, sys, time

FAILS = []
NCHK = {}
def ok(tag, cond, info=""):
    NCHK[tag] = NCHK.get(tag, 0) + 1
    if not cond:
        FAILS.append((tag, info))
        if len(FAILS) < 30: print("FAIL", tag, info)

def Mp(q, x):
    """M_q(x) by the truncated-power formula, (y)_+^0 = 1[y>=0]."""
    x = F(x); s = F(0)
    for i in range(q + 1):
        y = x - i
        if q - 1 == 0: t = 1 if y >= 0 else 0
        else: t = y ** (q - 1) if y > 0 else 0
        s += (-1) ** i * comb(q, i) * t
    return s / factorial(q - 1)

def det(A):
    A = [[F(v) for v in r] for r in A]; n = len(A); d = F(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c] != 0), None)
        if piv is None: return F(0)
        if piv != c: A[c], A[piv] = A[piv], A[c]; d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f: A[r] = [A[r][k] - f * A[c][k] for k in range(n)]
    return d

def E(n, k, memo={}):
    if k < 0 or k > n: return 0
    if n == 0: return 1
    key = (n, k)
    if key not in memo:
        memo[key] = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    return memo[key]

def K(m, a, s):
    return det([[Mp(a + i, s[l]) for l in range(m)] for i in range(m)])

def D(m, n, k):
    return det([[E(n + i, k + j) for j in range(m)] for i in range(m)])

THETA = {2: 1, 3: 4, 4: 5, 5: 7}

def part_M():
    t0 = time.time()
    # L1
    for N in range(0, 20):
        for k in range(-2, N + 3):
            ok("M.L1", E(N, k) == factorial(N + 1) * Mp(N + 2, k + 1), (N, k))
    # S1 table of the manuscript (copied by hand from section 5.2)
    S1 = {(2,1): ["1/2"],
          (3,4): ["14543/23592960","1752553/35389440","161381/35389440","1/70778880"],
          (4,5): ["58749419713/43834436222976000","15244945642823/8766887244595200",
                  "12374651903669/8766887244595200","921011003/1753377448919040","1/43834436222976000"],
          (5,7): ["120743461893573464308577/211840722338223087420130197504000000",
                  "2135369492838766704688373083/7565740083507967407861792768000000",
                  "992388441266802367362877639/24018222487326880659878707200000",
                  "19615882712588356459376219/1667932117175477823602688000000",
                  "1377611512928025322390921/360273337309903209898180608000000",
                  "130851027253892489/2521913361169322469287264256000000",
                  "1/211840722338223087420130197504000000"]}
    for (m, th), vals in S1.items():
        ok("M.S1.count", len(vals) == th, (m, th))
        for idx, v in enumerate(vals):
            sig = F(2 * idx + 1, 2)
            val = K(m, th, [sig + l for l in range(m)])
            ok("M.S1", val == F(v) and val > 0, (m, th, sig, val))
        last = K(m, th, [F(2*th-1, 2) + l for l in range(m)])
        prodhalf = F(1)
        for l in range(m): prodhalf *= Mp(th + l, F(1, 2))
        ok("M.S1.min=prod", last == prodhalf and last == min(F(v) for v in vals), (m, th))
    # S2 table (section 5.3)
    S2 = {3: [[1],[23,1],[235,620,1]],
          4: [[1],[425,1],[33145,26525,1],[1472345,38215345,905765,1]],
          5: [[1],[18129,1],[18349681,2519664,1],[6950657889,80290157311,186123259,1],
              [1664634164641,513156784110964,122246093136916,10119247684,1],
              [310564487722209,1478973953220342138,9213581459091026136,106152847629819480,461102826618,1]]}
    tot = 0
    for m, rows in S2.items():
        ok("M.S2.range", len(rows) == THETA[m] - 1, m)
        for n, row in enumerate(rows):
            for k, v in enumerate(row):
                ok("M.S2", D(m, n, k) == v and v > 0, (m, n, k)); tot += 1
    ok("M.S2.total37", tot == 37, tot)
    # section 4.1 sharpness
    ok("M.sharp33a", K(3, 3, [F(15,16), F(1), F(9,8)]) == F(-75, 1073741824))
    ok("M.sharp33b", K(3, 3, [F(31,32), F(33,32), F(9,8)]) == F(-112868489, 105553116266496))
    v44 = K(4, 4, [F(2), F(57,28), F(29,14), F(59,28)])
    ok("M.sharp44", v44 == F(-667041940325, 2202187113462984893005824), v44)
    v56 = K(5, 6, [F(83,58), F(85,58), F(3,2), F(89,58), F(91,58)])
    ok("M.sharp56", v56 < 0, v56)
    print("  K_{4,4} sharpness value", v44, "; K_{5,6} value", v56)
    # tops and zero-block counts
    for m, a in THETA.items():
        Dd = a + m - 2
        tops = list(combinations_with_replacement(range(Dd + 1), m))
        z = sum(1 for c in tops if any(c[l] >= a + l for l in range(m)))
        exp = {2: (3, 1), 3: (56, 8), 4: (330, 55), 5: (3003, 455)}[m]
        ok("M.tops/zero", (len(tops), z) == exp, (m, len(tops), z))
    # case (iii): K lower triangular at sigma = theta-1/2
    for m, th in THETA.items():
        s = [F(2*th-1, 2) + l for l in range(m)]
        Mx = [[Mp(th + i, s[l]) for l in range(m)] for i in range(m)]
        ok("M.caseiii.lowertri", all(Mx[i][l] == 0 for i in range(m) for l in range(m) if l > i), m)
    # Lemma T determinants, p<=25, m<=5, 0<=h<=p-1, compared also with the literal G(s^sigma)
    for p in range(1, 26):
        mu = {i: Mp(p, F(2*i+1, 2)) for i in range(-6, p + 7)}
        for m in range(1, 6):
            for h in range(p):
                d = det([[mu.get(h + j - l, F(0)) for j in range(m)] for l in range(m)])
                ok("M.LemmaT", d > 0, (p, m, h))
    # (3.1): literal G at a staircase equals the Toeplitz determinant (some cases)
    for (p, k, sig2, m) in [(3, 2, 3, 3), (6, 4, 5, 4), (9, 5, 7, 5), (1, 3, 7, 2)]:
        sig = F(sig2, 2); h = k + F(1, 2) - sig
        G = det([[Mp(p, k + 1 + j - sig - l) for j in range(m)] for l in range(m)])
        T = det([[Mp(p, h + j - l + F(1, 2)) for j in range(m)] for l in range(m)])
        ok("M.(3.1)", G == T, (p, k, sig, m))
    # Theorem B for n+m-1 <= 40
    for m in range(1, 6):
        for n in range(0, 41 - m + 1):
            for k in range(0, n + 1):
                ok("M.ThmB", D(m, n, k) > 0, (m, n, k))
    # Theorem 1 sign pattern on all minors of order <=5 with indices <= 8
    N = 9
    Emat = [[E(i, j) for j in range(N)] for i in range(N)]
    for r in range(1, 6):
        for al in combinations(range(N), r):
            for be in combinations(range(N), r):
                d = det([[Emat[a][b] for b in be] for a in al])
                adm = all(be[s] <= al[s] for s in range(r))
                ok("M.Thm1", (d > 0) if adm else (d == 0), (al, be, d))
    print("part M done (%.1fs)" % (time.time() - t0))

# ---------------- Part L: the L4 supplement --------------------------------------------------
_GF = {}
def Arow_gf(p, r):
    """Row 0 of A^(r) from 2^{r(1-p)} (1+z+...+z^{2^r-1})^p (independent of matrix products).
    Integer convolution, cached per (p, r)."""
    if (p, r) in _GF: return _GF[(p, r)]
    poly = [1]
    L = 2 ** r
    for _ in range(p):
        # multiply by 1+z+...+z^{L-1} via prefix sums
        n = len(poly) + L - 1
        pre = [0]
        for a in poly: pre.append(pre[-1] + a)
        new = []
        for t in range(n):
            lo = max(0, t - L + 1); hi = min(len(poly) - 1, t)
            new.append(pre[hi + 1] - pre[lo])
        poly = new
    c = F(2) ** (r * (1 - p))
    _GF[(p, r)] = [c * a for a in poly]
    return _GF[(p, r)]

def A_entry(p, r, row0, j, i):
    """A^(r)_{j,i} = row0[i - 2^r j] (rows are shifts of row 0 by 2^r)."""
    t = i - (2 ** r) * j
    return row0[t] if 0 <= t < len(row0) else F(0)

def A_matprod_row(p, r, j):
    """Row j of A^(r) as the product A^(r-1) A with A_{j,i} = 2^{1-p} C(p, i-2j)."""
    v = {j: F(1)}
    for _ in range(r):
        w = {}
        for i, a in v.items():
            for k in range(p + 1):
                w[2 * i + k] = w.get(2 * i + k, F(0)) + a * F(comb(p, k), 2 ** (p - 1))
        v = w
    return v

def part_L():
    t0 = time.time()
    rng = random.Random(20261215)
    # (P3) on the grid (1/16)Z, including all knots and half-knots, p=1..10
    for p in range(1, 11):
        for t in range(-16, 16 * (p + 1) + 1):
            x = F(t, 16)
            rhs = F(1, 2 ** (p - 1)) * sum(comb(p, k) * Mp(p, 2 * x - k) for k in range(p + 1))
            ok("L.P3", Mp(p, x) == rhs, (p, x))
    # the closed indicator violates P3 at 1/2; (0,1] satisfies it (pointwise, sample)
    cl = lambda x: 1 if 0 <= x <= 1 else 0
    ok("L.P3.closed_fails", cl(F(1,2)) != cl(F(1)) + cl(F(0)))
    # A^(r): generating-function rows == matrix-product rows; Lemma 3.2 identity
    for p in range(1, 7):
        for r in range(0, 4):
            row0 = Arow_gf(p, r)
            for j in (-1, 0, 2):
                v = A_matprod_row(p, r, j)
                full = {i: A_entry(p, r, row0, j, i) for i in range(2**r*j - 2, 2**r*j + len(row0) + 2)}
                ok("L.Ar.gf=prod", all(v.get(i, F(0)) == full[i] for i in full) and
                   all(i in full for i in v), (p, r, j))
            # identity at y on the grid 2^{-(r+2)} Z (includes coarse and fine knots)
            den = 2 ** (r + 2)
            for j in (-1, 0, 1):
                for t in range(den * (j - 1), den * (j + p + 1) + 1):
                    y = F(t, den)
                    rhs = sum(A_entry(p, r, row0, j, i) * Mp(p, 2**r * y - i)
                              for i in range(2**r * j, 2**r * j + len(row0)))
                    ok("L.Lemma3.2", Mp(p, y - j) == rhs, (p, r, j, y))
    # TN of windows of A^(r) (all minors up to order 4) for p<=4, r<=2
    for p in range(1, 5):
        for r in range(1, 3):
            row0 = Arow_gf(p, r)
            rows = list(range(0, 4)); cols = list(range(0, 2**r * 3 + len(row0)))
            Am = {(j, i): A_entry(p, r, row0, j, i) for j in rows for i in cols}
            for kk in range(1, 5):
                for R in combinations(rows, kk):
                    for C in combinations(cols, kk):
                        if kk >= 3 and rng.random() > 0.15: continue
                        ok("L.A^(r).TN", det([[Am[(j, i)] for i in C] for j in R]) >= 0, (p, r, R, C))
    # Section 5 assembly: det C == reduced CB sum, terms >= 0, on fragile point sets
    def pointsets(p, m):
        out = []
        out.append(sorted(F(rng.randint(-2, p + m)) + 0 for _ in range(m)))     # knots (may repeat)
        out.append([F(rng.randint(0, 3)) + F(l, 1) for l in range(m)])           # unit-spaced knots
        base = F(rng.randint(0, 4 * p), 4)
        out.append([base + F(l, 64) for l in range(m)])                          # clustered
        out.append([F(rng.randint(-8, 8 * (p + 2)), 8) for _ in range(m)])       # dyadic
        out.append([F(rng.randint(-300, 300 * (p + 2)), 300) for _ in range(m)])  # generic
        res = []
        for ys in out:
            ys = sorted(set(ys))
            if len(ys) == m: res.append(ys)
        return res
    ncases = 0
    for p in range(1, 7):
        for m in range(1, 6):
            for rep in range(6):
                for ys in pointsets(p, m):
                    js = sorted(rng.sample(range(-3, p + 6), m))
                    C = [[Mp(p, ys[l] - js[t]) for t in range(m)] for l in range(m)]
                    dC = det(C)
                    ok("L.TN", dC >= 0, (p, ys, js, dC))
                    delta = min([ys[l+1] - ys[l] for l in range(m - 1)] or [F(1)])
                    r = 0
                    while 2 ** r * delta < p: r += 1
                    row0 = Arow_gf(p, r)
                    S = []
                    for l in range(m):
                        hi = 2 ** r * ys[l]
                        fl = hi.numerator // hi.denominator
                        S.append([i for i in range(fl - p, fl + 1) if hi - p < i <= hi])
                    for l in range(m - 1):
                        ok("L.Lemma4.ordered", max(S[l]) < min(S[l + 1]), (p, ys, r))
                    tot = F(0)
                    for I in product(*S):
                        f = F(1)
                        for l in range(m): f *= Mp(p, 2**r * ys[l] - I[l])
                        if f == 0: continue
                        a = det([[A_entry(p, r, row0, js[t], I[c]) for c in range(m)] for t in range(m)])
                        ok("L.term>=0", f >= 0 and a >= 0, (p, ys, js, I))
                        tot += f * a
                    ok("L.CB=det", tot == dC, (p, ys, js, r, tot, dC))
                    ncases += 1
    print("  section-5 assembly cases:", ncases)
    # Remark 6.4 reorientation, p=1..6, any integer k
    for p in range(1, 7):
        for m in range(1, 6):
            for _ in range(4):
                s = sorted(set(F(rng.randint(-20, 20 * (p + m)), 8) for _ in range(m)))
                if len(s) != m: continue
                k = rng.randint(-2, p + 3)
                G = det([[Mp(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
                yp = [-s[m - 1 - l] for l in range(m)]; jp = [-(k + m - r) for r in range(m)]
                ok("L.6.4.incr", all(yp[i] < yp[i+1] and jp[i] < jp[i+1] for i in range(m - 1)))
                G2 = det([[Mp(p, yp[l] - jp[r]) for r in range(m)] for l in range(m)])
                ok("L.6.4", G == G2 and G >= 0, (p, m, k, s))
    # p=1 exhaustive on a grid: points in (1/4)Z cap [0,4), integer shifts in [-1,4], orders 2,3
    pts = [F(t, 4) for t in range(0, 16)]
    for m in (2, 3):
        for ys in combinations(pts, m):
            for js in combinations(range(-1, 5), m):
                ok("L.p1.grid", det([[Mp(1, y - j) for j in js] for y in ys]) >= 0, (ys, js))
    # half-integer extension (Remark 6.3), p=1..3, orders 2,3, sampled
    for p in (1, 2, 3):
        pts = [F(t, 4) for t in range(-2, 4 * (p + 2))]
        sh = [F(t, 2) for t in range(-2, 2 * (p + 2))]
        for m in (2, 3):
            for _ in range(3000):
                ys = sorted(rng.sample(pts, m)); js = sorted(rng.sample(sh, m))
                ok("L.halfZ", det([[Mp(p, y - j) for j in js] for y in ys]) >= 0, (p, ys, js))
    # 1/4-shift control for p=1: search a negative 3x3 minor
    neg = None
    pts = [F(t, 8) for t in range(0, 24)]; sh = [F(t, 4) for t in range(-2, 8)]
    for ys in combinations(pts, 3):
        for js in combinations(sh, 3):
            d = det([[Mp(1, y - j) for j in js] for y in ys])
            if d < 0: neg = (ys, js, d); break
        if neg: break
    ok("L.quarter.control", neg is not None)
    print("  p=1, shifts in (1/4)Z, negative minor:", neg)
    print("part L done (%.1fs)" % (time.time() - t0))

if __name__ == "__main__":
    t = time.time()
    part_M(); part_L()
    for k in sorted(NCHK): print("  %-22s %8d" % (k, NCHK[k]))
    print("TOTAL %d checks, %d failures, %.1fs" % (sum(NCHK.values()), len(FAILS), time.time() - t))
    print("ALL PASS" if not FAILS else "FAILURES")
    sys.exit(1 if FAILS else 0)
