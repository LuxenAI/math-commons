"""Referee's own exact B-spline and Eulerian helpers (written from the definitions only).

M_1 = 1_[0,1), M_{q+1}(x) = int_{x-1}^x M_q.  Truncated-power formula (proved by induction):
(q-1)! M_q(x) = sum_{i=0}^{q} (-1)^i C(q,i) (x-i)_+^{q-1}.
"""
from fractions import Fraction
from math import comb, factorial
from functools import lru_cache


@lru_cache(maxsize=None)
def piece(q, c):
    """Integer coefficients (ascending in t) of (q-1)! M_q(c+t) for t in [0,1], q >= 2."""
    assert q >= 2
    deg = q - 1
    coef = [0] * (deg + 1)
    for i in range(0, min(c, q) + 1):
        # (c - i + t)^deg
        s = (-1) ** i * comb(q, i)
        base = c - i
        for k in range(deg + 1):
            coef[k] += s * comb(deg, k) * base ** (deg - k)
    if c < 0 or c >= q:
        coef = [0] * (deg + 1)
    return tuple(coef)


def peval(coef, t):
    r = 0
    for a in reversed(coef):
        r = r * t + a
    return r


def pderiv(coef, r=1):
    c = list(coef)
    for _ in range(r):
        c = [k * c[k] for k in range(1, len(c))] or [0]
    return c


def M(q, x):
    """Exact M_q(x) for rational x, q >= 1, by the truncated-power formula."""
    x = Fraction(x)
    if q == 1:
        return Fraction(1) if 0 <= x < 1 else Fraction(0)
    s = Fraction(0)
    for i in range(q + 1):
        y = x - i
        if y > 0:
            s += (-1) ** i * comb(q, i) * y ** (q - 1)
    return s / factorial(q - 1)


def M_cdb(q, x, _memo={}):
    """Cox-de Boor recursion (q-1) M_q(x) = x M_{q-1}(x) + (q-x) M_{q-1}(x-1); independent evaluator."""
    x = Fraction(x)
    key = (q, x)
    if key in _memo:
        return _memo[key]
    if q == 1:
        v = Fraction(1) if 0 <= x < 1 else Fraction(0)
    else:
        v = (x * M_cdb(q - 1, x) + (q - x) * M_cdb(q - 1, x - 1)) / (q - 1)
    _memo[key] = v
    return v


@lru_cache(maxsize=None)
def E(n, k):
    """Eulerian E(n,k) = A(n+1,k) by the recurrence L0."""
    if n == 0:
        return 1 if k == 0 else 0
    if k < 0 or k > n:
        return 0
    return (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)


def det_bareiss(A):
    """Exact integer determinant by fraction-free Bareiss with row pivoting."""
    A = [list(r) for r in A]
    n = len(A)
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for i in range(k + 1, n):
                if A[i][k] != 0:
                    A[k], A[i] = A[i], A[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = A[i][j] * A[k][k] - A[i][k] * A[k][j]
                assert num % prev == 0
                A[i][j] = num // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


def det_frac(A):
    """Exact determinant over Q by Gaussian elimination (Fractions)."""
    A = [[Fraction(x) for x in r] for r in A]
    n = len(A)
    d = Fraction(1)
    for k in range(n):
        p = next((i for i in range(k, n) if A[i][k] != 0), None)
        if p is None:
            return Fraction(0)
        if p != k:
            A[k], A[p] = A[p], A[k]
            d = -d
        d *= A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] / A[k][k]
            if f:
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    return d
