#!/usr/bin/env python3
"""Checker for an order-kernel certificate (C kernel check6.c), independent of the generator.

Claim checked:  K_{m,a}(s) = det[M_{a+i}(s_l)]_{i,l<m} >= 0 for all real s_0 < ... < s_{m-1}.
Same certificate format and leaf test as order5/order-kernel/certifier/check.py (see README).

Nothing is imported from the generator (bern.py, gen6.py, minors.c).  Differences from the
generator: B-spline pieces by the Cox-de Boor recursion, Bernstein coefficients on dyadic
intervals by de Casteljau halving, integer vectors obtained by multiplying with the lcm of the
denominators (no gcd reduction), Laplace expansion along the first column, other primes.

Usage: python3 check6.py CERT.json [--part P/NP] [--spot S]
  --part P/NP : only top patterns with index = P mod NP (all parts are needed for a full check)
  --spot S    : per leaf, S random minors are recomputed exactly (Fraction elimination on the
                rational vectors) and must be >= 0 (default 1)
"""
import sys, os, json, random, math, ctypes
from fractions import Fraction as Fr
from math import comb, gcd
from itertools import combinations_with_replacement
import numpy as np

NJ, RM = 16, 16
HERE = os.path.dirname(os.path.abspath(__file__))


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


# primes in (2^61, 2^62), chosen differently from the generator (search upward from 2^61 + 2^40)
PR = []
_n = (1 << 61) + (1 << 40) + 1
while len(PR) < RM:
    if is_prime(_n):
        PR.append(_n)
    _n += 2
assert all((1 << 61) < p < (1 << 62) for p in PR)
PR_ARR = np.array(PR, dtype=np.uint64)
INV_ARR = np.zeros((RM, RM), dtype=np.uint64)
for i, p in enumerate(PR):
    for k, q in enumerate(PR):
        if k != i:
            INV_ARR[i, k] = pow(q, -1, p)


def pieces(qmax):
    """M_{q+1}(x) = (x M_q(x) + (q+1-x) M_q(x-1))/q ; piece c in local u = x - c."""
    P = {1: {0: [Fr(1)]}}
    for q in range(1, qmax):
        new = {}
        for c in range(q + 1):
            A, B = P[q].get(c, []), P[q].get(c - 1, [])
            res = [Fr(0)] * (q + 1)
            for k, x in enumerate(A):
                res[k] += c * x
                res[k + 1] += x
            for k, x in enumerate(B):
                res[k] += (q + 1 - c) * x
                res[k + 1] -= x
            new[c] = [x / q for x in res]
        P[q + 1] = new
    return P


def to_bernstein(p, D):
    return [sum((Fr(comb(j, k), comb(D, k)) * p[k] for k in range(min(j, len(p) - 1) + 1)), Fr(0))
            for j in range(D + 1)]


def halve(b):
    n = len(b) - 1
    left, right, cur = [b[0]], [b[-1]], list(b)
    for _ in range(n):
        cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
        left.append(cur[0])
        right.append(cur[-1])
    return left, right[::-1]


class Data:
    def __init__(self, m, a):
        self.m, self.a, self.D = m, a, a + m - 2
        self.P = pieces(a + m - 1)
        self.cellb = {}
        self.rat = {}
        self.pk = {}

    def rational(self, iv):
        if iv in self.rat:
            return self.rat[iv]
        c, num, L = iv
        assert 0 <= c <= self.D and 0 <= num < 2 ** L
        if c not in self.cellb:
            self.cellb[c] = [to_bernstein(self.P[self.a + i].get(c, [Fr(0)]), self.D)
                             for i in range(self.m)]
        out = []
        for row in self.cellb[c]:
            b = row
            for bit in range(L - 1, -1, -1):
                lo, hi = halve(b)
                b = hi if (num >> bit) & 1 else lo
            out.append(b)
        cols = [[out[i][j] for i in range(self.m)] for j in range(self.D + 1)]
        self.rat[iv] = cols
        return cols

    def pack(self, iv):
        if iv in self.pk:
            return self.pk[iv]
        m = self.m
        X = np.zeros((m, NJ))
        W = np.zeros((RM, m, NJ), dtype=np.uint64)
        HB = np.zeros(NJ, dtype=np.int32)
        for j, v in enumerate(self.rational(iv)):
            den = 1
            for x in v:
                den = den * x.denominator // gcd(den, x.denominator)
            w = [int(x * den) for x in v]          # positive multiple, integer
            assert all(Fr(wi, den) == x for wi, x in zip(w, v))
            e = max(abs(x).bit_length() for x in w)
            assert e <= 160
            for t in range(m):
                X[t, j] = math.ldexp(float(w[t]), -e)
                assert (X[t, j] == 0.0) == (w[t] == 0) and abs(X[t, j]) <= 1.0
                for r in range(RM):
                    W[r, t, j] = w[t] % PR[r]
            n2 = sum(x * x for x in w)
            h = 0
            while (1 << (2 * h)) < n2:
                h += 1
            HB[j] = h                                 # ||w||_2 <= 2^h
        res = (X, np.abs(X), W, HB)
        self.pk[iv] = res
        return res


class CStats(ctypes.Structure):
    _fields_ = [(k, ctypes.c_int64) for k in
                ('total', 'pos_f', 'zero_s', 'zero_m', 'pos_m', 'neg', 'primes_used', 'maxR')] + \
               [('fail', ctypes.c_int32), ('badJ', ctypes.c_int32 * 6), ('err', ctypes.c_int32)]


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


def det_frac(A):
    A = [row[:] for row in A]
    n, d = len(A), Fr(1)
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


def selftest(data):
    from math import factorial
    E = {(0, 0): 1}
    for N in range(1, 14):
        for k in range(N + 1):
            E[(N, k)] = (k + 1) * E.get((N - 1, k), 0) + (N - k + 1) * E.get((N - 1, k - 1), 0)
    Pe = pieces(15)
    for N in range(0, 13):
        for k in range(N + 1):
            assert E[(N, k)] == factorial(N + 1) * Pe[N + 2][k + 1][0]
    for c in range(data.D + 1):
        for iv in [(c, 0, 0), (c, 1, 1), (c, 5, 3), (c, 9, 4)]:
            cols = data.rational(iv)
            for t in [Fr(0), Fr(1, 3), Fr(7, 9), Fr(1)]:
                x = Fr(iv[1], 2 ** iv[2]) + t / 2 ** iv[2]
                for i in range(data.m):
                    p = data.P[data.a + i].get(c, [Fr(0)])
                    pv = sum((co * x ** k for k, co in enumerate(p)), Fr(0))
                    n = data.D
                    bv = sum((comb(n, j) * t ** j * (1 - t) ** (n - j) * cols[j][i]
                              for j in range(n + 1)), Fr(0))
                    assert pv == bv


def main():
    path = sys.argv[1]
    part, nparts, spot = 0, 1, 1
    args = sys.argv[2:]
    while args:
        if args[0] == '--part':
            part, nparts = map(int, args[1].split('/')); args = args[2:]
        elif args[0] == '--spot':
            spot = int(args[1]); args = args[2:]
        else:
            raise SystemExit('bad arg ' + args[0])
    cert = json.load(open(path))
    m, a, D = cert['m'], cert['a'], cert['D']
    assert D == a + m - 2 and 1 <= m <= 6 and a >= 1 and D + 1 <= NJ
    tops = [tuple(t) for t in cert['tops']]
    assert tops == list(combinations_with_replacement(range(D + 1), m)), 'tops incomplete'
    assert len(cert['tree']) == len(tops)
    lib = ctypes.CDLL(os.path.join(HERE, 'libcheck6.so'))
    f = lib.check_leaf
    f.argtypes = [ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 7 + [ctypes.POINTER(CStats)]
    f.restype = ctypes.c_int
    data = Data(m, a)
    selftest(data)
    rng = random.Random(4242 + part)
    tot = dict(leaves=0, minors=0, pos_f=0, zero_s=0, zero_m=0, pos_m=0, maxL=0, maxR=0)
    for ti, (cells, codes) in enumerate(zip(tops, cert['tree'])):
        if ti % nparts != part:
            continue
        stack = [tuple((c, 0, 0) for c in cells)]
        pos = 0
        while stack:
            pat = stack.pop()
            assert pos < len(codes), 'tree codes exhausted for top %d' % ti
            code = codes[pos]
            assert isinstance(code, int) and -1 <= code < m, 'bad code %r' % (code,)
            pos += 1
            if code != -1:
                for ch in reversed(children(pat, code)):
                    stack.append(ch)
                continue
            packs = [data.pack(iv) for iv in pat]
            X = np.ascontiguousarray(np.stack([p[0] for p in packs]))
            XA = np.ascontiguousarray(np.stack([p[1] for p in packs]))
            W = np.ascontiguousarray(np.stack([p[2] for p in packs]))
            HB = np.ascontiguousarray(np.stack([p[3] for p in packs]))
            same = np.array([0] + [int(pat[l] == pat[l - 1]) for l in range(1, m)], dtype=np.int32)
            st = CStats()
            rc = f(m, D, X.ctypes.data, XA.ctypes.data, W.ctypes.data, HB.ctypes.data,
                   PR_ARR.ctypes.data, INV_ARR.ctypes.data, same.ctypes.data, ctypes.byref(st))
            if rc != 0:
                raise SystemExit('FAIL (rc=%d) at pattern %r, J=%r' % (rc, pat, list(st.badJ)[:m]))
            expected, l = 1, 0
            while l < m:
                e = l
                while e < m and pat[e] == pat[l]:
                    e += 1
                expected *= comb(D + 1, e - l)
                l = e
            assert st.total == expected, ('minor count', pat, st.total, expected)
            assert st.pos_f + st.zero_s + st.zero_m + st.pos_m == st.total
            for _ in range(spot):   # exact recomputation of random minors
                J = []
                l = 0
                while l < m:
                    e = l
                    while e < m and pat[e] == pat[l]:
                        e += 1
                    J += sorted(rng.sample(range(D + 1), e - l))
                    l = e
                cols = [data.rational(pat[l])[J[l]] for l in range(m)]
                d = det_frac([[cols[l][i] for l in range(m)] for i in range(m)])
                assert d >= 0, ('spot check negative', pat, J)
            tot['leaves'] += 1
            tot['minors'] += st.total
            for k in ('pos_f', 'zero_s', 'zero_m', 'pos_m'):
                tot[k] += getattr(st, k)
            tot['maxL'] = max(tot['maxL'], max(iv[2] for iv in pat))
            tot['maxR'] = max(tot['maxR'], st.maxR)
        assert pos == len(codes), 'tree codes not fully consumed for top %d' % ti
    print('OK m=%d a=%d part %d/%d: leaves=%d minors=%d max_level=%d  [float>0 %d, struct0 %d, '
          'mod0 %d, mod>0 %d, max primes %d]'
          % (m, a, part, nparts, tot['leaves'], tot['minors'], tot['maxL'], tot['pos_f'],
             tot['zero_s'], tot['zero_m'], tot['pos_m'], tot['maxR']))


if __name__ == '__main__':
    main()
