"""Exact (integer arithmetic) structured scan of the divided-difference kernel Q for one (m,a).

For each admissible cell pattern, Q is evaluated EXACTLY at
  (i) every multiset choice of point values in {0,1/2,1} inside each group (Hermite /
      confluent configurations at knots and cell midpoints),
  (ii) nrand random dyadic points (denominator 2^bits) drawn from several structured
      distributions (uniform, near knots, clustered).
sign(K) = sign(Q) for distinct sorted points (positive row/column scalings only).
usage: exact_scan.py m a nrand seed [bits] [maxcell]
prints JSON: negatives found (pattern, u as fractions, sign, normalised value), and the
smallest normalised Q seen (excluding exact zeros) as near miss.
"""
import sys, json, random, math, itertools
from fractions import Fraction as F
from bsk import pieces_exact, patterns

def lcm(a, b):
    return a * b // math.gcd(a, b)

class IntKernel:
    def __init__(self, m, a, bits):
        self.m, self.a, self.D = m, a, 1 << bits
        self.rows = []
        self.Ls = []
        for i in range(m):
            q = a + i
            P = pieces_exact(q)
            L = 1
            for pc in P:
                for c in pc:
                    L = lcm(L, c.denominator)
            # integer coefficients per cell, pre-multiplied by D^(q-1-k)
            cells = []
            for pc in P:
                cells.append([int(c * L) * self.D ** (q - 1 - k) for k, c in enumerate(pc)])
            self.rows.append((q, cells))
            self.Ls.append(L)

    def matrix(self, pattern, K):
        """K: list of integer numerators (u = K/D) aligned with pattern."""
        m = self.m
        A = [[0] * m for _ in range(m)]
        l = 0
        while l < m:
            l2 = l
            while l2 + 1 < m and pattern[l2 + 1] == pattern[l]:
                l2 += 1
            c = pattern[l]
            pts = K[l:l2 + 1]
            r = len(pts)
            maxdeg = self.a + m - 2
            # H[t][d] = h_d(pts[:t+1]) (integers)
            H = []
            prev = None
            for t in range(r):
                row = [1] + [0] * maxdeg
                x = pts[t]
                for d in range(1, maxdeg + 1):
                    row[d] = (prev[d] if prev else 0) + x * row[d - 1]
                if prev is None:
                    row = [x ** d for d in range(maxdeg + 1)]
                H.append(row)
                prev = row
            for i, (q, cells) in enumerate(self.rows):
                if c >= q:
                    continue
                co = cells[c]
                for t in range(r):
                    Ht = H[t]
                    s = 0
                    for k in range(t, q):
                        s += co[k] * Ht[k - t]
                    A[i][l + t] = s
            l = l2 + 1
        return A

def bareiss(A):
    A = [row[:] for row in A]
    n = len(A)
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    sw = r
                    break
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        akk = A[k][k]
        for i in range(k + 1, n):
            aik = A[i][k]
            Ai = A[i]
            Ak = A[k]
            for j in range(k + 1, n):
                Ai[j] = (Ai[j] * akk - aik * Ak[j]) // prev
        prev = akk
    return sign * A[n - 1][n - 1]

def normalised_true(ker, pattern, A, d):
    """det / prod of column norms for the TRUE (unscaled) divided-difference matrix
    (float, log-space; only used for reporting margins, never for signs)."""
    if d == 0:
        return 0.0
    m = len(A)
    gs = group_slices(pattern)
    tcol = [0] * m
    for (l0, l1) in gs:
        for t in range(l1 - l0):
            tcol[l0 + t] = t
    logD = math.log(ker.D)
    lrs = [math.log(ker.Ls[i]) + (ker.rows[i][0] - 1) * logD for i in range(m)]
    lg = math.log(abs(d)) - sum(lrs)
    for l in range(m):
        lg += tcol[l] * logD
        # column norm of true entries: A[i][l] * D^t / rs_i
        terms = []
        for i in range(m):
            if A[i][l] != 0:
                terms.append(math.log(abs(A[i][l])) + tcol[l] * logD - lrs[i])
        if not terms:
            return 0.0
        mx = max(terms)
        lg -= mx + 0.5 * math.log(sum(math.exp(2 * (t - mx)) for t in terms))
    sg = 1.0 if d > 0 else -1.0
    return sg * math.exp(lg) if lg > -700 else sg * 0.0

def normalised(A, d):
    # d / prod column norms, computed in log space (exact ints can be huge)
    if d == 0:
        return 0.0
    lg = math.log(abs(d))
    for l in range(len(A)):
        s = sum(x * x for x in (A[i][l] for i in range(len(A))))
        if s == 0:
            return 0.0
        lg -= 0.5 * math.log(s)
    return math.copysign(math.exp(lg), d)

def group_slices(pattern):
    m = len(pattern)
    res = []
    l = 0
    while l < m:
        l2 = l
        while l2 + 1 < m and pattern[l2 + 1] == pattern[l]:
            l2 += 1
        res.append((l, l2 + 1))
        l = l2 + 1
    return res

def run(m, a, nrand, seed, bits=12, maxcell=None):
    rng = random.Random(seed)
    ker = IntKernel(m, a, bits)
    D = ker.D
    half = D // 2
    pats = patterns(m, a)
    if maxcell is not None:
        pats = [p for p in pats if p[-1] <= maxcell]
    negs = []
    near = (math.inf, None, None)
    neval = 0
    for pat in pats:
        gs = group_slices(pat)
        # structured multisets from {0, 1/2, 1}
        choices = []
        for (l0, l1) in gs:
            r = l1 - l0
            choices.append([list(c) for c in itertools.combinations_with_replacement([0, half, D], r)])
        pts = [sum(comb, []) for comb in itertools.product(*choices)]
        for _ in range(nrand):
            mode = rng.random()
            Kv = []
            for (l0, l1) in gs:
                r = l1 - l0
                if mode < 0.25:
                    g = [rng.randint(0, D) for _ in range(r)]
                elif mode < 0.5:   # near knots
                    g = [rng.choice([rng.randint(0, D >> 5), D - rng.randint(0, D >> 5)]) for _ in range(r)]
                elif mode < 0.75:  # cluster around a random centre
                    cen = rng.randint(0, D)
                    g = [min(D, max(0, cen + rng.randint(-(D >> 6), D >> 6))) for _ in range(r)]
                else:              # cluster at a knot
                    cen = rng.choice([0, D])
                    g = [min(D, max(0, cen + rng.randint(-(D >> 4), D >> 4))) for _ in range(r)]
                Kv += g
            pts.append(Kv)
        for Kv in pts:
            A = ker.matrix(pat, Kv)
            d = bareiss(A)
            neval += 1
            if d < 0:
                negs.append((pat, [str(F(k, D)) for k in Kv], normalised_true(ker, pat, A, d)))
            elif d > 0:
                v = normalised_true(ker, pat, A, d)
                if v < near[0]:
                    near = (v, pat, [str(F(k, D)) for k in Kv])
    return {'m': m, 'a': a, 'nrand': nrand, 'seed': seed, 'bits': bits, 'maxcell': maxcell,
            'npatterns': len(pats), 'nevals': neval, 'n_neg': len(negs),
            'neg_patterns': sorted(set(tuple(n[0]) for n in negs))[:50],
            'worst_neg': sorted(negs, key=lambda n: n[2])[:5],
            'smallest_neg_magnitude': sorted(negs, key=lambda n: -n[2])[:3],
            'near_miss_positive': near}

if __name__ == '__main__':
    m, a, nrand, seed = map(int, sys.argv[1:5])
    bits = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    maxcell = int(sys.argv[6]) if len(sys.argv) > 6 else None
    print(json.dumps(run(m, a, nrand, seed, bits, maxcell)))
