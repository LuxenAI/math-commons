#!/usr/bin/env python3
"""Exact checks for the strictness step and the finite range (standard library only).

For each (m, a0) in A0 below:
  (S1) K_{m,a0}(sigma, sigma+1, ..., sigma+m-1) > 0 for sigma = j + 1/2, j = 0..a0-1.
       Together with K >= 0 (check.py certificate), the B-spline collocation TP and the
       Schoenberg-Whitney theorem this gives D_m(n,k) > 0 for every n >= a0-1, 0 <= k <= n
       (README, section "Strict positivity").
  (S2) D_m(n,k) > 0 exactly for 0 <= k <= n <= a0-2 (the range not covered by the route);
       as an extra sanity check also for all n <= NMAX.
Sanity checks (not part of the proof):
  (T1) E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 25, with M from the Cox-de Boor recursion.
  (T2) the collocation determinant det[M_p(k+1+j-s_l)] at the chosen points is > 0 for
       p <= PMAX (Schoenberg-Whitney predicts this for every p >= 1).
"""
from fractions import Fraction as Fr
from math import factorial, floor
import sys

A0 = {1: 1, 2: 1, 3: 4, 4: 5, 5: 7}
NMAX = 60
PMAX = 40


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


P = pieces(max(30, PMAX + 2))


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


Emem = {}


def E(n, k):
    if k < 0 or k > n:
        return 0
    if n == 0:
        return 1
    if (n, k) not in Emem:
        Emem[(n, k)] = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    return Emem[(n, k)]


def Dm(m, n, k):
    return det([[E(n + i, k + j) for j in range(m)] for i in range(m)])


def main():
    # T1
    for N in range(26):
        for k in range(N + 1):
            assert E(N, k) == factorial(N + 1) * M(N + 2, k + 1), (N, k)
    print('T1 ok: E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 25')
    for m, a in sorted(A0.items()):
        # S1
        vals = []
        for j in range(a):
            sig = Fr(2 * j + 1, 2)
            Kv = det([[M(a + i, sig + l) for l in range(m)] for i in range(m)])
            assert Kv > 0, ('S1 fails', m, a, sig, Kv)
            vals.append(Kv)
        print('S1 ok: m=%d a0=%d: K(sigma+l) > 0 at sigma = 1/2..%d/2; min value %s'
              % (m, a, 2 * a - 1, min(vals)))
        # S2
        for n in range(0, NMAX + 1):
            for k in range(0, n + 1):
                d = Dm(m, n, k)
                assert d > 0, ('S2 fails', m, n, k, d)
        print('S2 ok: D_%d(n,k) > 0 for 0<=k<=n<=%d (needed: n <= %d)' % (m, NMAX, a - 2))
        # T2: collocation determinant at the strictness points, p <= PMAX, all relevant k
        cnt = 0
        for p in range(1, PMAX + 1):
            n = p + a - 2
            for k in range(0, n + 1):
                sig = Fr(2 * min(k + 1, a) - 1, 2)
                C = det([[M(p, k + 1 + j - (sig + l)) for j in range(m)] for l in range(m)])
                assert C > 0, ('T2 fails', m, a, p, k)
                cnt += 1
        print('T2 ok: m=%d: collocation det > 0 at chosen points for p<=%d (%d cases)'
              % (m, PMAX, cnt))
    print('ALL STRICT CHECKS PASSED')


if __name__ == '__main__':
    main()
