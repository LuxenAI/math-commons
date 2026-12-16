"""Exact Bernstein coefficient vectors of f = (M_a, ..., M_{a+m-1}) on dyadic intervals.

M_q : cardinal B-spline of order q with knots 0..q, M_1 = 1_[0,1).
An interval is a triple (c, num, L) = [c + num/2^L, c + (num+1)/2^L) inside the unit cell
[c, c+1).  On it each M_q is one polynomial piece.  We return its Bernstein coefficients of the
common degree D = a+m-2 in the local variable t in [0,1], as D+1 column vectors b_0..b_D in Q^m,
each replaced by the primitive integer vector with the same direction (a positive multiple).

Method (same mathematics as order5/order-kernel/certifier/bbcore.py, re-implemented):
truncated-power formula for the cell piece, affine substitution u = num/2^L + t/2^L, and the
power-to-Bernstein conversion b_j = sum_{k<=j} C(j,k)/C(D,k) p_k.

Also prepares the numeric data passed to the C kernel (minors.c):
  X  : float64 [m][16]  per column j (padded to 16), x_t = ldexp(float(w_t), -e_j) with
       e_j = max_t bitlength(|w_t|), so |x_t| <= 1 and x_t = w_t 2^-e_j (1 + delta), |delta| <= 2^-53
       (CPython int -> float conversion is correctly rounded; ldexp by a power of 2 is exact here).
  W  : uint64 [R][m][16] residues w_t mod p_r for the primes p_r (all in (2^61, 2^62)).
  HB : int32 [16]  HB_j = ceil(log2 ||w_j||_2), an upper bound used for the Hadamard bound.
"""
from fractions import Fraction
from math import comb, factorial, gcd
import math
import numpy as np

NJ = 16      # padded number of Bernstein indices (D+1 <= 16)
RMAX = 16     # number of primes available to the C kernel


def _is_prime(n):
    if n < 2:
        return False
    small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:          # deterministic for n < 3.3e24
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def primes_below_2_62(k):
    out = []
    n = (1 << 62) - 1
    while len(out) < k:
        if _is_prime(n):
            out.append(n)
        n -= 2
    assert all((1 << 61) < p < (1 << 62) for p in out)
    return out


PRIMES = primes_below_2_62(RMAX)


def piece_local(q, c):
    """Power coefficients (in u in [0,1)) of M_q(c+u): truncated power formula
    M_q(x) = 1/(q-1)! sum_{i=0}^{q} (-1)^i C(q,i) (x-i)_+^{q-1}."""
    deg = q - 1
    coef = [Fraction(0)] * (deg + 1)
    if c < 0 or c >= q:
        return coef
    for i in range(0, c + 1):           # (x - i)_+ = c - i + u >= 0 for i <= c
        s = (-1) ** i * comb(q, i)
        for k in range(deg + 1):
            coef[k] += s * comb(deg, k) * Fraction(c - i) ** (deg - k)
    f = factorial(deg)
    return [x / f for x in coef]


def affine(coef, x0, w):
    """coefficients of p(x0 + w t) in t."""
    n = len(coef) - 1
    out = [Fraction(0)] * (n + 1)
    for k, ck in enumerate(coef):
        if ck == 0:
            continue
        for r in range(k + 1):
            out[r] += ck * comb(k, r) * x0 ** (k - r) * w ** r
    return out


def to_bernstein(p, D):
    assert len(p) - 1 <= D
    return [sum((Fraction(comb(j, k), comb(D, k)) * p[k] for k in range(min(j, len(p) - 1) + 1)),
                Fraction(0)) for j in range(D + 1)]


def primitive(vec):
    den = 1
    for x in vec:
        den = den * x.denominator // gcd(den, x.denominator)
    iv = [int(x * den) for x in vec]
    g = 0
    for x in iv:
        g = gcd(g, abs(x))
    if g > 1:
        iv = [x // g for x in iv]
    return tuple(iv)


class Net:
    """Bernstein data for K_{m,a}."""

    def __init__(self, m, a):
        self.m, self.a, self.D = m, a, a + m - 2
        assert self.D + 1 <= NJ
        self.cache = {}
        self.pcache = {}

    def int_cols(self, iv):
        """D+1 primitive integer m-vectors (tuples)."""
        if iv in self.cache:
            return self.cache[iv]
        c, num, L = iv
        assert 0 <= num < 2 ** L
        x0 = Fraction(num, 2 ** L)
        w = Fraction(1, 2 ** L)
        rows = []
        for i in range(self.m):
            p = affine(piece_local(self.a + i, c), x0, w)
            rows.append(to_bernstein(p, self.D))
        cols = [primitive([rows[i][j] for i in range(self.m)]) for j in range(self.D + 1)]
        self.cache[iv] = cols
        return cols

    def packed(self, iv):
        """(X, XA, W, HB) numpy arrays for the C kernel."""
        if iv not in self.pcache:
            self.pcache[iv] = pack_cols(self.int_cols(iv), self.m)
        return self.pcache[iv]


def pack_cols(cols, m):
    """Numeric data for the C kernel from a list of <= NJ integer m-vectors."""
    assert len(cols) <= NJ
    X = np.zeros((m, NJ), dtype=np.float64)
    W = np.zeros((RMAX, m, NJ), dtype=np.uint64)
    HB = np.zeros(NJ, dtype=np.int32)
    for j, v in enumerate(cols):
        assert len(v) == m
        e = max(abs(x).bit_length() for x in v)
        assert e <= 150, 'column too large for the underflow argument'
        for t in range(m):
            X[t, j] = math.ldexp(float(v[t]), -e)
            assert (X[t, j] == 0) == (v[t] == 0)
            for r, p in enumerate(PRIMES):
                W[r, t, j] = v[t] % p
        S = sum(x * x for x in v)
        HB[j] = ((S - 1).bit_length() + 1) // 2 if S > 0 else 0
        assert S <= 4 ** int(HB[j])
    return (X, np.abs(X), W, HB)
