#!/usr/bin/env python3
"""Exact strictness and finite-range checks for m = 6, a0 = 8 (standard library only).

(S1) K_{6,8}(sigma, sigma+1, ..., sigma+5) > 0 for every half-integer sigma < 8,
     i.e. sigma in {1/2, 3/2, ..., 15/2}.  (For sigma < 0 or sigma + 5 >= 13 the kernel vanishes
     identically, so these are all half-integers that can occur in the window argument, which
     uses sigma = min(k+1, a0) - 1/2.)
(S2) D_6(n,k) = det(E(n+i, k+j))_{i,j<6} > 0 exactly for 0 <= k <= n <= NMAX = 60.
     Only n <= a0 - 2 = 6 is needed by the route; the rest is a sanity check.
Sanity checks (not part of the route):
(T1) E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 25 (M from the Cox-de Boor recursion).
(T2) the collocation determinant det[M_p(k+1+j - s*_l)]_{l,j<6} at s*_l = sigma + l,
     sigma = min(k+1, 8) - 1/2, is > 0 for 1 <= p <= PMAX, n = p + 6, 0 <= k <= n
     (Schoenberg-Whitney predicts this for every p >= 1).
Optional argument: NMAX (default 60).
"""
import sys
from fractions import Fraction as Fr
from math import factorial, floor

M_, A0 = 6, 8
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 60
PMAX = 40


def pieces(qmax):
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


P = pieces(PMAX + 2 if PMAX + 2 > 28 else 28)


def M(q, x):
    x = Fr(x)
    c = floor(x)
    if c < 0 or c >= q:
        return Fr(0)
    u = x - c
    return sum((co * u ** k for k, co in enumerate(P[q][c])), Fr(0))


def det(A):
    A = [list(map(Fr, r)) for r in A]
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


Emem = {}


def E(n, k):
    if k < 0 or k > n:
        return 0
    if n == 0:
        return 1
    if (n, k) not in Emem:
        Emem[(n, k)] = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    return Emem[(n, k)]


def main():
    for N in range(26):
        for k in range(N + 1):
            assert E(N, k) == factorial(N + 1) * M(N + 2, k + 1), (N, k)
    print('T1 ok: E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 25')
    m, a = M_, A0
    for j in range(a):
        sig = Fr(2 * j + 1, 2)
        Kv = det([[M(a + i, sig + l) for l in range(m)] for i in range(m)])
        assert Kv > 0, ('S1 fails', sig, Kv)
        print('S1 ok: K_{6,8}(%s + l, l=0..5) = %s  (~ %.6e)' % (sig, Kv, float(Kv)))
    # outside 0 < sigma, sigma + 5 < 13 the kernel vanishes (a column is zero)
    for sig in (Fr(-1, 2), Fr(17, 2)):
        assert det([[M(a + i, sig + l) for l in range(m)] for i in range(m)]) == 0
    print('S1 ok: all half-integers sigma < %d' % a)
    mn = None
    for n in range(0, NMAX + 1):
        for k in range(0, n + 1):
            d = det([[E(n + i, k + j) for j in range(m)] for i in range(m)])
            assert d > 0 and d.denominator == 1, ('S2 fails', n, k, d)
            if n <= a - 2:
                print('S2 needed: D_6(%d,%d) = %d' % (n, k, d))
    print('S2 ok: D_6(n,k) > 0 for 0<=k<=n<=%d (needed: n <= %d)' % (NMAX, a - 2))
    cnt = 0
    for p in range(1, PMAX + 1):
        n = p + a - 2
        for k in range(0, n + 1):
            sig = Fr(2 * min(k + 1, a) - 1, 2)
            C = det([[M(p, k + 1 + j - (sig + l)) for j in range(m)] for l in range(m)])
            assert C > 0, ('T2 fails', p, k)
            cnt += 1
    print('T2 ok: collocation det > 0 at the chosen points for p<=%d (%d cases)' % (PMAX, cnt))
    print('ALL STRICT CHECKS PASSED (m=6, a0=8)')


if __name__ == '__main__':
    main()
