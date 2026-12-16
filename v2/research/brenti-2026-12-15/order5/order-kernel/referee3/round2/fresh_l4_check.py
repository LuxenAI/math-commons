"""Fresh referee's own exact check of supplement/L4-PROOF.md (written without reading
supplement/l4_proof_checks.py). Exact Fraction / int arithmetic only.
Run from order-kernel/:  nice python3 -I -B referee3/round2/fresh_l4_check.py"""
from fractions import Fraction as Fr
from itertools import combinations
from math import comb, factorial
import random, sys, time

random.seed(20261215)
T0 = time.time()
fails = 0
counts = {}
def check(tag, cond, info=''):
    global fails
    counts[tag] = counts.get(tag, 0) + 1
    if not cond:
        fails += 1
        if fails < 20:
            print('FAIL', tag, info)

# ---------- two independent evaluators of M_p ----------
def M_tp(p, x):
    """truncated powers (F1); (y)_+^0 = 1[y>=0], so M_1 = 1_[0,1)"""
    x = Fr(x)
    s = Fr(0)
    for i in range(p + 1):
        y = x - i
        if p == 1:
            t = 1 if y >= 0 else 0
        else:
            t = y ** (p - 1) if y > 0 else 0
        s += (-1) ** i * comb(p, i) * t
    return s / factorial(p - 1)

def poly_int(c):            # antiderivative coefficients, constant 0
    return [Fr(0)] + [Fr(a) / (k + 1) for k, a in enumerate(c)]
def poly_ev(c, x):
    r = Fr(0)
    for a in reversed(c):
        r = r * x + a
    return r
PIECES = {1: {0: [Fr(1)]}}  # PIECES[p][c] = polynomial of M_p on [c, c+1)
def pieces(p):
    if p in PIECES:
        return PIECES[p]
    prev = pieces(p - 1)
    new = {}
    for c in range(p):
        # M_p(x) = int_{x-1}^{x} M_{p-1}, for x in [c, c+1):
        #   = int_{x-1}^{c} piece_{c-1} + int_{c}^{x} piece_c
        # shift: piece polys are in the global variable x
        res = {}
        if c - 1 in prev:
            P = poly_int(prev[c - 1])            # antiderivative in s
            # F(c) - F(x-1): expand F(x-1) as poly in x
            Fc = poly_ev(P, Fr(c))
            sh = shift_poly(P, -1)
            res = add_poly([Fc], [-a for a in sh])
        if c in prev:
            P = poly_int(prev[c])
            res = add_poly(res if res else [Fr(0)], add_poly(P, [-poly_ev(P, Fr(c))]))
        new[c] = res
    PIECES[p] = new
    return new
def add_poly(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
def shift_poly(P, d):       # Q(x) = P(x+d)
    out = [Fr(0)] * len(P)
    for k, a in enumerate(P):
        for i in range(k + 1):
            out[i] += a * comb(k, i) * Fr(d) ** (k - i)
    return out
def M_pc(p, x):
    x = Fr(x)
    c = x.numerator // x.denominator          # floor
    pc = pieces(p)
    if c not in pc:
        return Fr(0)
    return poly_ev(pc[c], x)

M = M_tp
# evaluator agreement
for p in range(1, 11):
    for _ in range(150):
        x = Fr(random.randint(-3 * 48, (p + 2) * 48), 48)
        check('E0 evaluators agree', M_tp(p, x) == M_pc(p, x), (p, x))
    for x in range(-2, p + 3):
        check('E0 evaluators agree', M_tp(p, x) == M_pc(p, x), (p, x))

# ---------- (P3) two-scale relation at every kind of point ----------
for p in range(1, 11):
    pts = [Fr(k, 16) for k in range(-16, 16 * (p + 1) + 1)] + \
          [Fr(random.randint(-500, 500 * (p + 1)), random.choice([7, 9, 11, 13, 999])) for _ in range(60)]
    for x in pts:
        rhs = Fr(2) ** (1 - p) * sum(comb(p, k) * M(p, 2 * x - k) for k in range(p + 1))
        check('P3 two-scale', M(p, x) == rhs, (p, x))

# ---------- refinement matrices, as dict rows, built by explicit matrix products ----------
def A_row(p, j):
    return {2 * j + k: Fr(comb(p, k), 2 ** (p - 1)) for k in range(p + 1)}
def Ar_row(p, r, j):
    row = {j: Fr(1)}
    for _ in range(r):
        new = {}
        for i, a in row.items():
            for i2, b in A_row(p, i).items():
                new[i2] = new.get(i2, 0) + a * b
        row = {k: v for k, v in new.items() if v != 0}
    return row

# Lemma 3.2 identity, integer j, any real y (incl. knots, dyadic points)
for p in range(1, 7):
    for r in range(0, 5):
        for j in range(-2, 3):
            row = Ar_row(p, r, j)
            # support claim of the remark (not used): {2^r j, ..., 2^r j + (2^r-1)p}
            check('A^(r) support', set(row) == set(range(2 ** r * j, 2 ** r * j + (2 ** r - 1) * p + 1)), (p, r, j))
            ys = [Fr(k, 4) for k in range(-4, 4 * (p + 3))] + [Fr(random.randint(-300, 300 * (p + 3)), 97) for _ in range(8)]
            for y in ys:
                lhs = M(p, y - j)
                rhs = sum(a * M(p, 2 ** r * y - i) for i, a in row.items())
                check('L3.2 refinement identity', lhs == rhs, (p, r, j, y))

# exact determinant (Bareiss-free: fraction Gaussian elimination)
def det(mat):
    a = [list(map(Fr, r)) for r in mat]
    n = len(a)
    d = Fr(1)
    for c in range(n):
        piv = next((i for i in range(c, n) if a[i][c] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != c:
            a[c], a[piv] = a[piv], a[c]
            d = -d
        d *= a[c][c]
        for i in range(c + 1, n):
            f = a[i][c] / a[c][c]
            if f:
                for k in range(c, n):
                    a[i][k] -= f * a[c][k]
    return d

# TN of A^(r): all minors of order <= 4 on a window, rows chosen non-consecutively too
for p in range(1, 5):
    for r in range(1, 3):
        rows_idx = [0, 1, 2, 4]
        rows = {j: Ar_row(p, r, j) for j in rows_idx}
        cols = sorted(set().union(*[set(v) for v in rows.values()]))
        for k in range(1, 5):
            for R in combinations(rows_idx, k):
                for C in combinations(cols, k):
                    d = det([[rows[j].get(i, 0) for i in C] for j in R])
                    check('A^(r) TN', d >= 0, (p, r, R, C, d))

# ---------- the composed argument (section 5) on adversarial configurations ----------
def config(kind, m, p):
    if kind == 'knots':
        ys = sorted(random.sample(range(-2, p + m + 3), m)); ys = list(map(Fr, ys))
    elif kind == 'half':
        ys = sorted(random.sample(range(-4, 2 * (p + m + 2)), m)); ys = [Fr(v, 2) for v in ys]
    elif kind == 'cluster':
        base = Fr(random.randint(-2, p + 1))
        offs = sorted(random.sample(range(-3, 4), m)); ys = [base + Fr(o, 64) for o in offs]
    else:
        ys = sorted(set(Fr(random.randint(-200, 200 * (p + 2)), 173) for _ in range(m)))
        while len(ys) < m:
            ys = sorted(set(ys + [Fr(random.randint(-200, 200 * (p + 2)), 173)]))
    js = sorted(random.sample(range(-3, p + m + 2), m))
    return ys, js

ncb = 0
for p in range(1, 7):
    for m in range(1, 5):
        for kind in ['knots', 'half', 'cluster', 'generic']:
            for _ in range(6 if m >= 4 else 10):
                ys, js = config(kind, m, p)
                C = [[M(p, y - j) for j in js] for y in ys]
                dC = det(C)
                check('L4-TN det>=0 (composed configs)', dC >= 0, (p, ys, js, dC))
                if m == 1:
                    continue
                delta = min(ys[l + 1] - ys[l] for l in range(m - 1))
                r = 0
                while 2 ** r * delta < p:
                    r += 1
                # Lemma 4: ordered supports of the fine matrix
                # support of fine row l, scanned on a band of width p+10 around 2^r y_l (M_p = 0 off [0,p) by (P2))
                def band(y):
                    c = (2 ** r * y).numerator // (2 ** r * y).denominator
                    return [i for i in range(c - p - 5, c + 6) if M(p, 2 ** r * y - i) != 0]
                F_supp = [band(y) for y in ys]
                for l in range(m - 1):
                    if F_supp[l] and F_supp[l + 1]:
                        check('Lemma 4 ordered supports', max(F_supp[l]) < min(F_supp[l + 1]), (p, ys, r))
                Arows = [Ar_row(p, r, j) for j in js]
                W = sorted(set().union(*[set(a) for a in Arows]))
                if len(W) > 18:
                    # reduced sum over S_0 x ... x S_{m-1} (only those S can give nonzero F-minors)
                    Ssets = [[i for i in F_supp[l]] for l in range(m)]
                    total = Fr(0)
                    def rec(l, chosen):
                        global total
                        if l == m:
                            Fm = 1
                            for ll, i in enumerate(chosen):
                                Fm *= M(p, 2 ** r * ys[ll] - i)
                            Am = det([[Arows[t].get(i, 0) for i in chosen] for t in range(m)])
                            check('CB term >= 0', Fm * Am >= 0)
                            total += Fm * Am
                            return
                        for i in Ssets[l]:
                            rec(l + 1, chosen + [i])
                    rec(0, [])
                    check('CB reduced sum == det', total == dC, (p, ys, js))
                else:
                    total = Fr(0)
                    for S in combinations(W, m):
                        Fm = det([[M(p, 2 ** r * y - i) for i in S] for y in ys])
                        Am = det([[Arows[t].get(i, 0) for i in S] for t in range(m)])   # A^(r)[J,S]
                        check('CB full-sum term >= 0', Fm >= 0 and Am >= 0, (p, ys, js, S))
                        total += Fm * Am
                    check('CB full sum == det', total == dC, (p, ys, js))
                ncb += 1
print('composed-argument configurations with m>=2:', ncb)

# ---------- end result on many minors (orders <= 5), p = 1..8 ----------
for p in range(1, 9):
    for _ in range(250):
        m = random.randint(2, 5)
        kind = random.choice(['knots', 'half', 'cluster', 'generic'])
        ys, js = config(kind, m, p)
        d = det([[M(p, y - j) for j in js] for y in ys])
        check('L4-TN end result', d >= 0, (p, ys, js, d))

# ---------- Remark 6.4 reorientation: G_{p,k}(s) = det[M_p(y'_l - j'_r)] ----------
for p in range(1, 7):
    for _ in range(40):
        m = random.randint(1, 5); k = random.randint(-3, 6)
        s = sorted(set(Fr(random.randint(-100, 100 * (p + k + m + 2)), 37) for _ in range(m)))
        m = len(s)
        G = det([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
        yp = [-s[m - 1 - l] for l in range(m)]; jp = [-(k + m - r) for r in range(m)]
        check('R6.4 strictly increasing', all(yp[i] < yp[i + 1] for i in range(m - 1)) and all(jp[i] < jp[i + 1] for i in range(m - 1)))
        G2 = det([[M(p, yp[l] - jp[r]) for r in range(m)] for l in range(m)])
        check('R6.4 reorientation identity', G == G2, (p, k, s))
        check('R6.4 G>=0', G >= 0)

# ---------- integer-shift restriction: negative controls and the 1/2 Z extension ----------
def search_negative(p, q, tries=60000):
    """targeted search: shifts clustered in a window of length 3 of (1/q)Z, points on the grid (1/(12q))Z
    near them (negative minors need overlapping supports)"""
    # first the hand-built p=1 example for (1/3)Z, checked exactly
    if (p, q) == (1, 3):
        ys, js = [Fr(1, 2), Fr(5, 6), Fr(7, 6)], [Fr(0), Fr(1, 3), Fr(2, 3)]
        d = det([[M(p, y - j) for j in js] for y in ys])
        if d < 0:
            return ys, js, d
    g = 12 * q
    for _ in range(tries):
        js = sorted(random.sample(range(0, 3 * q), 3)); js = [Fr(v, q) for v in js]
        lo, hi = int(js[0] * g) - g // 2, int((js[-1] + p) * g) + g // 2
        ys = sorted(random.sample(range(lo, hi), 3)); ys = [Fr(v, g) for v in ys]
        d = det([[M(p, y - j) for j in js] for y in ys])
        if d < 0:
            return ys, js, d
    return None
for (p, q) in [(1, 3), (2, 3), (1, 4), (2, 4), (3, 4)]:
    res = search_negative(p, q)
    check('negative control found (shifts in Z/%d, p=%d)' % (q, p), res is not None)
    if res:
        print('  negative minor, p=%d, shifts in Z/%d: y=%s j=%s det=%s' % (p, q, [str(v) for v in res[0]], [str(v) for v in res[1]], res[2]))
for p in range(1, 6):
    for _ in range(300):
        m = random.randint(2, 4)
        js = sorted(random.sample(range(-4, 2 * (p + m + 2)), m)); js = [Fr(v, 2) for v in js]
        ys = sorted(random.sample(range(-2 * 48, (p + m + 3) * 48), m)); ys = [Fr(v, 48) for v in ys]
        d = det([[M(p, y - j) for j in js] for y in ys])
        check('half-integer shifts TN (Remark 6.3)', d >= 0, (p, ys, js, d))

for k in sorted(counts):
    print('%-45s %d' % (k, counts[k]))
print('TOTAL %d checks, %d failures, %.1f s' % (sum(counts.values()), fails, time.time() - T0))
print('ALL PASS' if fails == 0 else 'FAILURES')
sys.exit(1 if fails else 0)
