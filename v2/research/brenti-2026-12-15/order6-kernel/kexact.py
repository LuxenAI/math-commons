"""Exact evaluation of M_q (Cox-de Boor recursion on pieces) and K_{m,a}(s)."""
from fractions import Fraction as Fr
from math import floor


def pieces(qmax):
    P = {1: {0: [Fr(1)]}}
    for q in range(1, qmax):
        new = {}
        for c in range(q + 1):
            A = P[q].get(c, [])
            B = P[q].get(c - 1, [])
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


P = pieces(70)


def M(q, x):
    x = Fr(x)
    c = floor(x)
    if c < 0 or c >= q:
        return Fr(0)
    u = x - c
    return sum((coef * u ** k for k, coef in enumerate(P[q][c])), Fr(0))


def det(A):
    A = [list(map(Fr, r)) for r in A]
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


def K(m, a, s):
    return det([[M(a + i, sl) for sl in s] for i in range(m)])
