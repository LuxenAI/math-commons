#!/usr/bin/env python3
"""Minimal independent exact checker for an order-kernel certificate.

Claim checked:  K_{m,a}(s) = det[M_{a+i}(s_l)]_{i,l<m} >= 0  for all real s_0 < ... < s_{m-1}.

Only the Python standard library is used.  All arithmetic is exact (int / Fraction).
Nothing is imported from the generator.

Usage:  python3 check.py cert_m5_a7.json [--part P/NP] [--spot S]
  --part P/NP : check only top-level patterns with index = P mod NP (for parallel runs;
                all parts must be run for a complete check)
  --spot S    : per leaf, re-evaluate S randomly chosen minors by Fraction Gaussian
                elimination from the unscaled Bernstein vectors (cross-check, default 3)

Certificate format (JSON):
  m, a, D (= a+m-2)
  tops : list of the cell tuples c_0 <= ... <= c_{m-1}, c_l in {0..D}; must be exactly all
         nondecreasing tuples, in itertools.combinations_with_replacement order.
  tree : for each top pattern, a preorder list of integer codes.
         -1      : leaf (all admissible Bernstein minors must be >= 0)
         l >= 0  : split the dyadic interval at position l (together with every position in its
                   group of equal intervals, positions s..e-1) into left/right halves; the r = e-s
                   children are, in this order, k = r, r-1, ..., 0 points in the left half.
Intervals are triples (c, num, L) = [c + num/2^L, c + (num+1)/2^L).

Mathematical justification (see README): on an interval I with local variable t in [0,1],
f(x) = (M_a(x),...,M_{a+m-1}(x)) = sum_j b_j B^D_j(t) with Bernstein coefficient vectors b_j.
For s ordered with s_l in I_l (pattern I_0 <= ... <= I_{m-1}), multilinearity and
antisymmetrisation inside each group give
   K(s) = sum_J det[b_{J}] * prod_groups det[B^D_{j_k}(t_l)],
the sum running over index tuples J strictly increasing inside each group.  Bernstein
collocation minors at ordered points are >= 0 (total positivity of the Bernstein basis), so
det[b_J] >= 0 for all such J implies K >= 0 on the pattern region.  Each b_j is replaced by a
positive multiple with integer entries, which does not change signs.
"""
import sys, json, random
from fractions import Fraction as Fr
from math import comb, gcd
from itertools import combinations, combinations_with_replacement


# ---------- B-spline pieces by the Cox-de Boor / convolution recursion ----------
# M_{q+1}(x) = ( x M_q(x) + (q+1-x) M_q(x-1) ) / q ,  M_1 = 1_[0,1).
def pieces(qmax):
    P = {1: {0: [Fr(1)]}}
    for q in range(1, qmax):
        new = {}
        for c in range(q + 1):
            A = P[q].get(c, [])
            B = P[q].get(c - 1, [])
            res = [Fr(0)] * (q + 1)
            for k, x in enumerate(A):      # (c+u) * A(u)
                res[k] += c * x
                res[k + 1] += x
            for k, x in enumerate(B):      # (q+1-c-u) * B(u)
                res[k] += (q + 1 - c) * x
                res[k + 1] -= x
            new[c] = [x / q for x in res]
        P[q + 1] = new
    return P


def to_bernstein(p, D):
    """power coefficients on [0,1] -> Bernstein coefficients of degree D."""
    return [sum((Fr(comb(j, k), comb(D, k)) * p[k] for k in range(min(j, len(p) - 1) + 1)), Fr(0))
            for j in range(D + 1)]


def decasteljau_half(b):
    """split Bernstein coefficients on [0,1] into those on [0,1/2] and [1/2,1]."""
    n = len(b) - 1
    left, right = [b[0]], [b[-1]]
    cur = list(b)
    for r in range(1, n + 1):
        cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
        left.append(cur[0])
        right.append(cur[-1])
    return left, right[::-1]


class Net:
    def __init__(self, m, a):
        self.m, self.a, self.D = m, a, a + m - 2
        self.P = pieces(a + m - 1)
        self.cell = {}
        self.cache = {}

    def cell_bern(self, c):
        if c not in self.cell:
            rows = []
            for i in range(self.m):
                q = self.a + i
                p = self.P[q].get(c, [Fr(0)])
                rows.append(to_bernstein(p, self.D))
            self.cell[c] = rows
        return self.cell[c]

    def rational_cols(self, iv):
        c, num, L = iv
        assert 0 <= num < 2 ** L
        rows = self.cell_bern(c)
        out = []
        for r in rows:
            b = r
            for bit in range(L - 1, -1, -1):
                lft, rgt = decasteljau_half(b)
                b = rgt if (num >> bit) & 1 else lft
            out.append(b)
        return [[out[i][j] for i in range(self.m)] for j in range(self.D + 1)]

    def int_cols(self, iv):
        if iv not in self.cache:
            cols = []
            for v in self.rational_cols(iv):
                den = 1
                for x in v:
                    den = den * x.denominator // gcd(den, x.denominator)
                cols.append([int(x * den) for x in v])   # positive multiple
            self.cache[iv] = cols
        return self.cache[iv]


# ---------- minors by Laplace expansion along the FIRST column (suffix recursion) ----------
def check_pattern(net, pat, spot, rng):
    m, D = net.m, net.D
    rowsets = {k: list(combinations(range(m), k)) for k in range(m + 1)}
    index = {k: {S: i for i, S in enumerate(rowsets[k])} for k in range(m + 1)}
    # suffix states: list of (first j of suffix, vector over rowsets of size len(suffix)), with tuple
    states = [((), (1,))]
    for l in range(m - 1, -1, -1):
        cols = net.int_cols(pat[l])
        k = m - l          # new suffix length
        same = (l + 1 < m and pat[l + 1] == pat[l])
        tab = []
        for T in rowsets[k]:
            tab.append([(pos, t, index[k - 1][T[:pos] + T[pos + 1:]]) for pos, t in enumerate(T)])
        new = []
        for (J, vec) in states:
            for j in range(D + 1):
                if same and not j < J[0]:
                    continue
                v = cols[j]
                out = []
                for ent in tab:
                    s = 0
                    for (pos, t, si) in ent:
                        x = v[t] * vec[si]
                        s = s - x if pos & 1 else s + x
                    out.append(s)
                new.append(((j,) + J, out))
        states = new
    expected = 1
    l = 0
    while l < m:
        e = l
        while e < m and pat[e] == pat[l]:
            e += 1
        expected *= comb(D + 1, e - l)
        l = e
    assert len(states) == expected, 'minor enumeration incomplete'
    for (J, vec) in states:
        if vec[0] < 0:
            return False, J
    # spot checks with Fraction elimination on the unscaled rational vectors
    for _ in range(spot):
        J, vec = states[rng.randrange(len(states))]
        cols = [net.rational_cols(pat[l])[J[l]] for l in range(m)]
        scale = Fr(1)
        for l in range(m):
            iv = net.int_cols(pat[l])[J[l]]
            # find ratio int/rational for this column
            for x, y in zip(iv, cols[l]):
                if y != 0:
                    scale *= Fr(x) / y
                    break
        d = det_frac([[cols[l][i] for l in range(m)] for i in range(m)])
        if d * scale != vec[0]:
            raise AssertionError('spot check mismatch at %r %r' % (pat, J))
    return True, len(states)


def det_frac(A):
    A = [row[:] for row in A]
    n = len(A)
    d = Fr(1)
    for i in range(n):
        piv = next((r for r in range(i, n) if A[r][i] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != i:
            A[i], A[piv] = A[piv], A[i]
            d = -d
        d *= A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            if f:
                for c in range(i, n):
                    A[r][c] -= f * A[i][c]
    return d


def selftest(net):
    """Consistency of the B-spline pieces and the Bernstein / de Casteljau conversions."""
    from math import factorial
    P = net.P
    # (i) the recursion reproduces the Eulerian numbers: E(N,k) = (N+1)! M_{N+2}(k+1)
    E = {(0, 0): 1}
    for N in range(1, 12):
        for k in range(N + 1):
            E[(N, k)] = (k + 1) * E.get((N - 1, k), 0) + (N - k + 1) * E.get((N - 1, k - 1), 0)
    Pe = pieces(13)
    for N in range(0, 11):
        for k in range(N + 1):
            val = Pe[N + 2][k + 1][0]          # value of M_{N+2} at x = k+1 (piece k+1, u = 0)
            assert E[(N, k)] == factorial(N + 1) * val
    # (ii) Bernstein forms on dyadic subintervals agree with the power form
    def bern_eval(b, t):
        n = len(b) - 1
        return sum((comb(n, j) * t ** j * (1 - t) ** (n - j) * b[j] for j in range(n + 1)), Fr(0))
    for c in range(net.D + 1):
        for iv in [(c, 0, 0), (c, 1, 1), (c, 5, 3)]:
            cols = net.rational_cols(iv)
            for t in [Fr(0), Fr(1, 3), Fr(7, 9), Fr(1)]:
                x = Fr(iv[1], 2 ** iv[2]) + t / 2 ** iv[2]
                for i in range(net.m):
                    p = net.P[net.a + i].get(c, [Fr(0)])
                    pv = sum((coef * x ** k for k, coef in enumerate(p)), Fr(0))
                    bv = bern_eval([cols[j][i] for j in range(net.D + 1)], t)
                    assert pv == bv, ('selftest', iv, t, i)


def children(pat, l):
    c, num, L = pat[l]
    lo, hi = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
    s = l
    while s > 0 and pat[s - 1] == pat[l]:
        s -= 1
    e = l + 1
    while e < len(pat) and pat[e] == pat[l]:
        e += 1
    r = e - s
    return [pat[:s] + (lo,) * k + (hi,) * (r - k) + pat[e:] for k in range(r, -1, -1)]


def main():
    path = sys.argv[1]
    part, nparts, spot = 0, 1, 3
    args = sys.argv[2:]
    while args:
        if args[0] == '--part':
            part, nparts = map(int, args[1].split('/'))
            args = args[2:]
        elif args[0] == '--spot':
            spot = int(args[1])
            args = args[2:]
        else:
            raise SystemExit('bad arg ' + args[0])
    cert = json.load(open(path))
    m, a, D = cert['m'], cert['a'], cert['D']
    assert D == a + m - 2 and m >= 1 and a >= 1
    tops = [tuple(t) for t in cert['tops']]
    expect = list(combinations_with_replacement(range(D + 1), m))
    assert tops == expect, 'top-level patterns are not all nondecreasing cell tuples in [0,D]'
    assert len(cert['tree']) == len(tops)
    net = Net(m, a)
    selftest(net)
    rng = random.Random(12345 + part)
    nleaves = nminors = maxL = 0
    for ti, (cells, codes) in enumerate(zip(tops, cert['tree'])):
        if ti % nparts != part:
            continue
        stack = [tuple((c, 0, 0) for c in cells)]
        pos = 0
        while stack:
            pat = stack.pop()
            code = codes[pos]
            pos += 1
            if code == -1:
                ok, info = check_pattern(net, pat, spot, rng)
                if not ok:
                    raise SystemExit('FAIL: negative minor at pattern %r, J=%r' % (pat, info))
                nleaves += 1
                nminors += info
                maxL = max(maxL, max(iv[2] for iv in pat))
            else:
                assert 0 <= code < m
                for ch in reversed(children(pat, code)):
                    stack.append(ch)
        assert pos == len(codes), 'tree codes not fully consumed for top %d' % ti
    print('OK m=%d a=%d part %d/%d: leaves=%d minors=%d max_level=%d'
          % (m, a, part, nparts, nleaves, nminors, maxL))


if __name__ == '__main__':
    main()
