#!/usr/bin/env python3
"""Exact checks for ADDENDUM.md (order-6 addendum), standard library only.

Independent of the other scripts in this directory: M_q is evaluated by the truncated-power
formula  M_q(x) = (1/(q-1)!) sum_{i=0}^{q} (-1)^i C(q,i) (x-i)_+^{q-1}  (q >= 2), M_1 = 1_[0,1),
not by the Cox-de Boor recursion used in strict_check6.py, kexact.py and check6.py.
Determinants: fraction-free Bareiss (integers) or Fraction Gaussian elimination.

a0 = 8 throughout, p = n + 2 - a0, sigma = min(k+1, a0) - 1/2, s*_l = sigma + l.

(L1)  E(N,k) = (N+1)! M_{N+2}(k+1) for 0 <= N <= 30, -2 <= k <= N+2 (E = 0 off 0..N).
(L2)  entry level of R1 for a0 = 8: int M_{8+i}(s) M_p(x - s) ds = M_{8+i+p}(x) exactly for
      0 <= i <= 5, 1 <= p <= 12 and every integer x (piecewise-polynomial integration), hence
      E(n+i,k+j) = (n+i+1)! int M_{8+i}(s) M_p(k+1+j-s) ds for n = p + 6.
(W)   window, for every m = 1..6, every n with a0-1 <= n <= a0+60 and every 0 <= k <= n:
        (W1) p >= 1;  (W2) sigma in {1/2, 3/2, ..., a0-1/2} (the S1 set);
        (W3) k+1-p < sigma < k+1  (exact);
        (W4) every diagonal entry M_p(k+1+l - s*_l) = M_p(k+1-sigma) of the collocation matrix is > 0;
        (W5) the full collocation determinant det[M_p(k+1+j-s*_l)]_{l,j<m} is > 0 (exact; this is
             a sanity check of total nonnegativity + Schoenberg-Whitney, not a proof step).
(S1)  K_{m,8}(sigma + l, l < m) > 0 exactly for m = 1..6 and sigma in {1/2, ..., 15/2};
      the m = 6 values are compared with the values printed in ../logs/strict_check6_out.txt.
      (S1-tri) at sigma = 15/2 the matrix is triangular and K_{m,8} = prod_l 2^-(7+l)/(7+l)!.
(S2)  D_m(n,k) > 0 exactly for m = 1..6 and 0 <= k <= n <= a0-2 = 6 (needed), and as a sanity
      check for 0 <= k <= n <= a0+60 = 68.
"""
import os, sys, time
from fractions import Fraction as Fr
from math import comb, factorial, floor

A0 = 8
MMAX = 6
NTOP = A0 + 60
T0 = time.time()
LOGDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')


# ---------------------------------------------------------------- B-splines (truncated powers)
def M(q, x):
    x = Fr(x)
    if q == 1:
        return Fr(1) if 0 <= x < 1 else Fr(0)
    if x <= 0 or x >= q:
        return Fr(0)
    s = Fr(0)
    for i in range(q + 1):
        if x > i:
            s += (-1) ** i * comb(q, i) * (x - i) ** (q - 1)
    return s / factorial(q - 1)


def piece(q, c):
    """coefficients (in u) of M_q(c + u), 0 <= u < 1, from the truncated-power formula."""
    if q == 1:
        return [Fr(1 if c == 0 else 0)]
    if c < 0 or c >= q:
        return [Fr(0)] * q
    co = [Fr(0)] * q
    for i in range(c + 1):           # (c + u - i)^(q-1), c - i >= 0
        d = c - i
        for r in range(q):           # binomial expansion in u
            co[r] += (-1) ** i * comb(q, i) * comb(q - 1, r) * Fr(d) ** (q - 1 - r)
    return [x / factorial(q - 1) for x in co]


def polymul(a, b):
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return r


def reflect(a):
    """coefficients of P(1-u) from those of P(u)."""
    r = [Fr(0)] * len(a)
    for k, x in enumerate(a):
        for t in range(k + 1):       # (1-u)^k = sum_t C(k,t) (-u)^t
            r[t] += x * comb(k, t) * (-1) ** t
    return r


def integ01(a):
    return sum((x / (k + 1) for k, x in enumerate(a)), Fr(0))


# ---------------------------------------------------------------- Eulerian numbers, determinants
EM = {}


def E(n, k):
    if n < 0 or k < 0 or k > n:
        return 0
    if n == 0:
        return 1
    key = (n, k)
    if key not in EM:
        EM[key] = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    return EM[key]


def bareiss(A):
    A = [list(r) for r in A]
    n, sign, prev = len(A), 1, 1
    for i in range(n - 1):
        if A[i][i] == 0:
            sw = next((r for r in range(i + 1, n) if A[r][i] != 0), None)
            if sw is None:
                return 0
            A[i], A[sw] = A[sw], A[i]
            sign = -sign
        for r in range(i + 1, n):
            for c in range(i + 1, n):
                A[r][c] = (A[r][c] * A[i][i] - A[r][i] * A[i][c]) // prev
        prev = A[i][i]
    return sign * A[n - 1][n - 1]


def fdet(A):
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


def ok(name, msg):
    print('[OK] %s: %s' % (name, msg), flush=True)


def main():
    # (L1)
    cnt = 0
    for N in range(31):
        for k in range(-2, N + 3):
            assert E(N, k) == factorial(N + 1) * M(N + 2, k + 1), ('L1', N, k)
            cnt += 1
    ok('L1', 'E(N,k) = (N+1)! M_{N+2}(k+1) for 0<=N<=30, -2<=k<=N+2 (%d exact comparisons; '
       'truncated-power M)' % cnt)

    # (L2) entry level of R1 for a0 = 8
    cnt = 0
    for i in range(MMAX):
        a = A0 + i
        for p in range(1, 13):
            for x in range(-1, a + p + 2):
                tot = Fr(0)
                for c in range(-1, a + 1):          # s in [c, c+1): M_a(c+u), M_p(x-c-u) = M_p((x-c-1) + (1-u))
                    tot += integ01(polymul(piece(a, c), reflect(piece(p, x - c - 1))))
                assert tot == M(a + p, x), ('L2', a, p, x)
                cnt += 1
    ok('L2', 'int M_{8+i}(s) M_p(x-s) ds = M_{8+i+p}(x) exactly for i<=5, 1<=p<=12, all integer x '
       '(%d identities); with L1 this is E(n+i,k+j) = (n+i+1)! int M_{8+i}(s) M_p(k+1+j-s) ds' % cnt)

    # (S1) for m = 1..6 at a0 = 8
    sigmas = [Fr(2 * t + 1, 2) for t in range(A0)]
    S1 = {}
    for m in range(1, MMAX + 1):
        for sg in sigmas:
            K = fdet([[M(A0 + i, sg + l) for l in range(m)] for i in range(m)])
            assert K > 0, ('S1', m, sg, K)
            S1[(m, sg)] = K
        mn = min(S1[(m, sg)] for sg in sigmas)
        ok('S1', 'K_{%d,8}(sigma+l, l<%d) > 0 for sigma = 1/2..15/2; min %.4e at sigma = %s'
           % (m, m, float(mn), min(sigmas, key=lambda s: S1[(m, s)])))
    # compare (6,8) with the generator-side log
    try:
        txt = open(os.path.join(LOGDIR, 'strict_check6_out.txt')).read()
        agree = 0
        for sg in sigmas:
            needle = 'K_{6,8}(%s + l, l=0..5) = %s ' % (sg, S1[(6, sg)])
            assert needle in txt, ('S1 value differs from logs/strict_check6_out.txt', sg)
            agree += 1
        ok('S1', 'the 8 exact values K_{6,8}(sigma+l) agree with ../logs/strict_check6_out.txt '
           '(computed there by Cox-de Boor pieces)')
    except FileNotFoundError:
        print('[--] S1: ../logs/strict_check6_out.txt not found, comparison skipped')
    # sigma = a0 - 1/2: triangular matrix, K = prod_l M_{a0+l}(a0+l-1/2) = prod_l 2^-(a0+l-1)/(a0+l-1)!
    for m in range(1, MMAX + 1):
        sg = Fr(2 * A0 - 1, 2)
        Mx = [[M(A0 + i, sg + l) for l in range(m)] for i in range(m)]
        assert all(Mx[i][l] == 0 for i in range(m) for l in range(m) if l > i)
        tri = Fr(1)
        for l in range(m):
            tri *= Fr(1, 2 ** (A0 + l - 1) * factorial(A0 + l - 1))
        assert S1[(m, sg)] == tri, ('S1-tri', m)
    ok('S1-tri', 'at sigma = 15/2 the matrix [M_{8+i}(sigma+l)] is triangular and K_{m,8} = '
       'prod_l 2^-(7+l)/(7+l)! for m = 1..6 (K_{6,8} = %s)' % S1[(6, Fr(15, 2))])
    for sg in (Fr(-1, 2), Fr(17, 2)):
        assert fdet([[M(A0 + i, sg + l) for l in range(6)] for i in range(6)]) == 0

    # (W) window
    cache = {}
    ncase = 0
    sigset = set(sigmas)
    for n in range(A0 - 1, NTOP + 1):
        p = n + 2 - A0
        assert p >= 1                                                   # W1
        for k in range(0, n + 1):
            sg = Fr(2 * min(k + 1, A0) - 1, 2)
            assert sg in sigset, ('W2', n, k)                           # W2
            assert k + 1 - p < sg < k + 1, ('W3', n, k)                 # W3
            c = k + 1 - sg                                              # diagonal argument
            assert M(p, c) > 0, ('W4', n, k)                            # W4: 0 < c < p
            key = (p, c)
            if key not in cache:
                cache[key] = [fdet([[M(p, c + j - l) for j in range(m)] for l in range(m)])
                              for m in range(1, MMAX + 1)]
            for m in range(1, MMAX + 1):
                # diagonal entry (l,l) of the m x m collocation matrix is M_p(k+1+l-(sigma+l)) = M_p(c)
                assert all(M(p, k + 1 + l - (sg + l)) == M(p, c) for l in range(m))
                assert cache[key][m - 1] > 0, ('W5', m, n, k)
                ncase += 1
    ok('W', 'for m=1..6, %d<=n<=%d, 0<=k<=n (%d (m,n,k) cases, %d distinct (p, k+1-sigma)): '
       'p>=1, sigma in S1 set, k+1-p < sigma < k+1, all diagonal collocation entries > 0, '
       'collocation det > 0' % (A0 - 1, NTOP, ncase, len(cache)))

    # (S2)
    need = []
    for m in range(1, MMAX + 1):
        cnt = 0
        for n in range(0, NTOP + 1):
            for k in range(0, n + 1):
                d = bareiss([[E(n + i, k + j) for j in range(m)] for i in range(m)])
                assert d > 0, ('S2', m, n, k, d)
                cnt += 1
                if n <= A0 - 2 and m == 6:
                    need.append((n, k, d))
        ok('S2', 'D_%d(n,k) > 0 for 0<=k<=n<=%d (%d values; needed only n <= %d)' % (m, NTOP, cnt, A0 - 2))
    txt = open(os.path.join(LOGDIR, 'strict_check6_out.txt')).read()
    for (n, k, d) in need:
        assert ('S2 needed: D_6(%d,%d) = %d\n' % (n, k, d)) in txt, ('S2 differs', n, k)
    ok('S2', 'the 28 needed values D_6(n,k), n <= 6, agree with ../logs/strict_check6_out.txt')
    print('ALL ADDENDUM WINDOW CHECKS PASSED (a0=8, m<=6)  wall %.1f s' % (time.time() - T0))


if __name__ == '__main__':
    main()
