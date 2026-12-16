#!/usr/bin/env python3
"""Referee's own exact B-spline / Eulerian toolkit (standard library only).

Written from the definitions, without importing or copying any script of this directory.
  M_1 = 1_[0,1),  M_{q+1}(x) = int_{x-1}^{x} M_q(y) dy   (convolution with M_1).
Pieces: on cell [c, c+1), M_q(c+u) = sum_k P[q][c][k] u^k (exact Fractions), obtained from the
convolution:  P_{q+1,c}(u) = int_u^1 P_{q,c-1}(v) dv + int_0^u P_{q,c}(v) dv.
A second, independent evaluator uses the truncated-power formula; the two are compared.
Eulerian numbers: by the descent recurrence, by a permutation count (small n) and by the
alternating-sum formula E(N,j) = sum_t (-1)^t C(N+2,t) (j+1-t)^(N+1).
"""
from fractions import Fraction as Fr
from math import comb, factorial, floor
from itertools import permutations

_P = {1: {0: [Fr(1)]}}


def _antider(poly):
    return [Fr(0)] + [x / (k + 1) for k, x in enumerate(poly)]


def _ev(poly, u):
    r = Fr(0)
    for x in reversed(poly):
        r = r * u + x
    return r


def pieces(q):
    """dict c -> coefficient list (in u) of M_q(c+u), 0 <= u < 1, c = 0..q-1."""
    while max(_P) < q:
        qq = max(_P)
        new = {}
        for c in range(qq + 1):
            res = [Fr(0)] * (qq + 1)
            if c - 1 in _P[qq]:              # int_u^1 P_{q,c-1} = A(1) - A(u)
                A = _antider(_P[qq][c - 1])
                tot = sum(A, Fr(0))
                res[0] += tot
                for k, x in enumerate(A):
                    res[k] -= x
            if c in _P[qq]:                  # int_0^u P_{q,c} = A(u)
                A = _antider(_P[qq][c])
                for k, x in enumerate(A):
                    res[k] += x
            while len(res) > 1 and res[-1] == 0:
                res.pop()
            new[c] = res
        _P[qq + 1] = new
    return _P[q]


def M(q, x):
    """M_q(x) exactly from the convolution pieces (half-open cells)."""
    x = Fr(x)
    c = floor(x)
    P = pieces(q)
    if c not in P:
        return Fr(0)
    return _ev(P[c], x - c)


def M_tp(q, x):
    """M_q(x) from the truncated-power formula (q >= 2); M_1 = 1_[0,1)."""
    x = Fr(x)
    if q == 1:
        return Fr(1) if 0 <= x < 1 else Fr(0)
    s = Fr(0)
    for i in range(q + 1):
        if x > i:
            s += (-1) ** i * comb(q, i) * (x - i) ** (q - 1)
    return s / factorial(q - 1)


_E = {}


def E(n, k):
    """Eulerian number: permutations of n+1 letters with k descents (descent recurrence)."""
    if n < 0 or k < 0 or k > n:
        return 0
    if n == 0:
        return 1
    if (n, k) not in _E:
        _E[(n, k)] = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    return _E[(n, k)]


def E_perm(n):
    """row n by brute force over permutations of n+1 letters."""
    row = [0] * (n + 1)
    for p in permutations(range(n + 1)):
        row[sum(1 for i in range(n) if p[i] > p[i + 1])] += 1
    return row


def E_alt(N, j):
    if j < 0 or j > N:
        return 0
    return sum((-1) ** t * comb(N + 2, t) * (j + 1 - t) ** (N + 1) for t in range(j + 1))


def fdet(A):
    """exact determinant, Fraction Gaussian elimination with row swaps."""
    A = [[Fr(x) for x in r] for r in A]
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


def ldet(A):
    """exact determinant by Laplace expansion along the first row (independent of fdet)."""
    n = len(A)
    if n == 0:
        return 1
    if n == 1:
        return A[0][0]
    s = 0
    for j in range(n):
        if A[0][j]:
            minor = [r[:j] + r[j + 1:] for r in A[1:]]
            s += (-1) ** j * A[0][j] * ldet(minor)
    return s
