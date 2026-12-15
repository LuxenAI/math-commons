"""Core exact routines for the order-kernel certificate (generator side).

M_q : cardinal B-spline of order q, knots 0..q, M_1 = 1_[0,1).
f(x) = (M_a(x), M_{a+1}(x), ..., M_{a+m-1}(x))  (column vector, row i = order a+i).
K_{m,a}(s) = det[f(s_0), ..., f(s_{m-1})].

An interval is a triple (c, num, L) meaning [c + num/2^L, c + (num+1)/2^L), a dyadic
subinterval of the unit cell [c, c+1).  On it every M_q is a polynomial (the cell piece).
BB vectors: Bernstein coefficients (common degree D = a+m-2) of f on the interval,
each coefficient vector scaled by a positive rational to a primitive integer vector.
"""
from fractions import Fraction
from math import comb, factorial, gcd
from functools import lru_cache
import numpy as np


def lcm(a, b):
    return a * b // gcd(a, b)


@lru_cache(maxsize=None)
def piece_local(q, c):
    """Power coefficients in u of M_q(c+u), u in [0,1) (truncated power formula)."""
    deg = q - 1
    coef = [Fraction(0)] * (deg + 1)
    if c < 0 or c >= q:
        return tuple(coef)
    for i in range(0, c + 1):
        s = (-1) ** i * comb(q, i)
        # (c - i + u)^deg
        for k in range(deg + 1):
            coef[k] += s * comb(deg, k) * Fraction(c - i) ** (deg - k)
    f = factorial(deg)
    return tuple(x / f for x in coef)


def taylor_shift_scale(coef, x0, w):
    """coef: power coefficients p(u); return coefficients of p(x0 + w t) in t."""
    n = len(coef) - 1
    out = [Fraction(0)] * (n + 1)
    for k in range(n + 1):
        if coef[k] == 0:
            continue
        # coef[k] (x0 + w t)^k
        for r in range(k + 1):
            out[r] += coef[k] * comb(k, r) * x0 ** (k - r) * w ** r
    return out


def power_to_bernstein(p, D):
    """power coefficients (degree <= D) -> Bernstein coefficients of degree D on [0,1]."""
    b = []
    for j in range(D + 1):
        s = Fraction(0)
        for k in range(min(j, len(p) - 1) + 1):
            if p[k]:
                s += Fraction(comb(j, k), comb(D, k)) * p[k]
        b.append(s)
    return b


def scale_primitive(vec):
    den = 1
    for x in vec:
        den = lcm(den, x.denominator)
    iv = [int(x * den) for x in vec]
    g = 0
    for x in iv:
        g = gcd(g, abs(x))
    if g > 1:
        iv = [x // g for x in iv]
    return tuple(iv)


class Kernel:
    def __init__(self, m, a):
        self.m, self.a = m, a
        self.D = a + m - 2
        self.cache = {}

    def bb(self, iv):
        """iv=(c,num,L). Returns list of D+1 primitive integer m-vectors (tuples)."""
        if iv in self.cache:
            return self.cache[iv]
        c, num, L = iv
        x0 = Fraction(num, 2 ** L)
        w = Fraction(1, 2 ** L)
        rows = []
        for i in range(self.m):
            q = self.a + i
            p = taylor_shift_scale(list(piece_local(q, c)), x0, w)
            rows.append(power_to_bernstein(p, self.D))
        cols = [scale_primitive([rows[i][j] for i in range(self.m)]) for j in range(self.D + 1)]
        self.cache[iv] = cols
        return cols


def subsets(m, k):
    from itertools import combinations
    return list(combinations(range(m), k))


_wedge_tables = {}


def wedge_table(m, k):
    """For step from Lambda^k to Lambda^{k+1}: list over T (size k+1, lex) of
    [(index of T minus t in Lambda^k ordering, t, sign)]."""
    key = (m, k)
    if key in _wedge_tables:
        return _wedge_tables[key]
    Sk = subsets(m, k)
    idx = {S: i for i, S in enumerate(Sk)}
    tab = []
    for T in subsets(m, k + 1):
        ent = []
        for pos, t in enumerate(T):
            S = T[:pos] + T[pos + 1:]
            sign = (-1) ** (pos + k)
            ent.append((idx[S], t, sign))
        tab.append(ent)
    _wedge_tables[key] = tab
    return tab


def pattern_minors(K, pattern):
    """pattern: tuple of m intervals (nondecreasing; equal intervals form groups).
    Returns (minors as 1-D numpy object array, index array (N x m) of j choices)."""
    m, D = K.m, K.D
    # Lambda^0: one prefix, value 1
    A = np.empty((1, 1), dtype=object)
    A[0, 0] = 1
    idxs = np.zeros((1, 0), dtype=np.int16)
    for l in range(m):
        cols = K.bb(pattern[l])
        V = np.array(cols, dtype=object)  # (D+1) x m
        P = A.shape[0]
        Q = D + 1
        # admissible pairs
        if l > 0 and pattern[l] == pattern[l - 1]:
            last = idxs[:, l - 1].astype(np.int64)
            pp, jj = np.nonzero(np.arange(Q)[None, :] > last[:, None])
        else:
            pp = np.repeat(np.arange(P), Q)
            jj = np.tile(np.arange(Q), P)
        tab = wedge_table(m, l)
        B = np.empty((len(pp), len(tab)), dtype=object)
        Ap = A[pp]
        Vj = V[jj]
        for ti, ent in enumerate(tab):
            acc = None
            for (si, t, sign) in ent:
                term = Ap[:, si] * Vj[:, t]
                if sign < 0:
                    term = -term
                acc = term if acc is None else acc + term
            B[:, ti] = acc
        A = B
        idxs = np.concatenate([idxs[pp], jj[:, None].astype(np.int16)], axis=1)
    return A[:, 0], idxs
