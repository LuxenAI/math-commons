#!/usr/bin/env python3
"""
explore_r10.py -- exploratory exact computations for the order-10 assembly of GLUING-AE.md section 7.

NOT a proof step of anything claimed in GLUING-AE.md. It computes, from the definitions:

  S2(10,17)  D_m(n,k) = det(E(n+i, k+j))_{i,j<m} for 1 <= m <= 10 and 0 <= k <= n <= 15 = theta-2,
             by integer Bareiss and by Fraction elimination; all must be > 0. E(n,k) = A(n+1,k) from the
             Eulerian recurrence, checked against a brute-force descent count for n <= 6. The values with
             m <= 9 and n <= 13 are compared with ../../order7plus/certs/strict_r9_t15.json.
  S1(10,17)  K_{m,17}(sigma, ..., sigma+m-1) for sigma in {1/2, ..., 33/2} and m <= 10 (170 values),
             all > 0, and the value at sigma = 33/2 equals prod_l M_{17+l}(1/2). Under GLUING-AE these
             values are not needed (section 7.2); they are a cross-check only.

Stdlib only (integers, fractions.Fraction). Run: nice python3 -I -B explore_r10.py
"""
import itertools
import json
import os
import sys
import time
from fractions import Fraction as Fr
from math import comb, factorial

HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = os.path.normpath(os.path.join(HERE, '..', '..', 'order7plus', 'certs'))
FAILS = []


def check(tag, ok, msg):
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ': ' + msg, flush=True)
    if not ok:
        FAILS.append(tag)


def det_int(M):
    n = len(M)
    A = [list(r) for r in M]
    sign, prev = 1, 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    A[k], A[r] = A[r], A[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


def det_frac(M):
    n = len(M)
    A = [[Fr(e) for e in r] for r in M]
    d = Fr(1)
    for k in range(n):
        piv = next((r for r in range(k, n) if A[r][k] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            d = -d
        d *= A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] / A[k][k]
            if f:
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    return d


def eulerian_table(nmax):
    """E[n][k] = A(n+1, k): permutations of {1..n+1} with exactly k descents; 0 for k > n"""
    A = {1: {0: 1}}
    for N in range(2, nmax + 2):
        A[N] = {}
        for k in range(0, N):
            A[N][k] = (k + 1) * A[N - 1].get(k, 0) + (N - k) * A[N - 1].get(k - 1, 0)
    width = 2 * nmax + 4
    return [[A[n + 1].get(k, 0) for k in range(width)] for n in range(nmax + 1)]


def descents_bruteforce(nmax):
    out = []
    for n in range(nmax + 1):
        row = [0] * (n + 1)
        for p in itertools.permutations(range(n + 1)):
            row[sum(1 for i in range(n) if p[i] > p[i + 1])] += 1
        out.append(row)
    return out


def M(q, x):
    x = Fr(x)
    if x <= 0 or x >= q:
        return Fr(0)
    fl = x.numerator // x.denominator
    return sum((-1) ** l * comb(q, l) * (x - l) ** (q - 1) for l in range(0, min(fl, q) + 1)) / factorial(q - 1)


def main():
    t0 = time.time()
    r, theta = 10, 17
    nreq = theta - 2
    E = eulerian_table(nreq + r + 2)
    bf = descents_bruteforce(6)
    check('L0', all(E[n][k] == bf[n][k] for n in range(7) for k in range(n + 1))
          and all(E[n][k] == 0 for n in range(7) for k in range(n + 1, n + 5)),
          'Eulerian recurrence = brute-force descent count for n <= 6; E(n,k) = 0 for k > n')
    vals = {}
    bad = 0
    nonpos = 0
    for m in range(1, r + 1):
        for n in range(0, nreq + 1):
            for k in range(0, n + 1):
                Mx = [[E[n + i][k + j] for j in range(m)] for i in range(m)]
                d = det_int(Mx)
                if m <= 6 and Fr(d) != det_frac(Mx):
                    bad += 1
                if d <= 0:
                    nonpos += 1
                vals[(m, n, k)] = d
    # Fraction cross-check on a deterministic subset of the larger orders
    sub = 0
    for (m, n, k), d in vals.items():
        if m >= 7 and (n + k + m) % 5 == 0:
            sub += 1
            if Fr(d) != det_frac([[E[n + i][k + j] for j in range(m)] for i in range(m)]):
                bad += 1
    check('S2(10,17)', nonpos == 0 and bad == 0,
          '%d values D_m(n,k), 1 <= m <= 10, 0 <= k <= n <= %d: all > 0 = %s; integer Bareiss = Fraction '
          'elimination on all m <= 6 and on %d values with m >= 7 (mismatches %d)'
          % (len(vals), nreq, nonpos == 0, sub, bad))
    d9 = json.load(open(os.path.join(CERTS, 'strict_r9_t15.json')))
    cmp_n = 0
    mism = 0
    for ms, rows in d9['S2_required_values'].items():
        m = int(ms)
        for row in rows:
            n = row['n']
            for k, v in enumerate(row['D']):
                if (m, n, k) in vals:
                    cmp_n += 1
                    if vals[(m, n, k)] != int(v):
                        mism += 1
    check('S2 overlap', cmp_n > 0 and mism == 0,
          'values with m <= 9, n <= 13 equal those stored in order7plus/certs/strict_r9_t15.json '
          '(%d compared, %d mismatches)' % (cmp_n, mism))
    # S1 cross-check (not needed under GLUING-AE)
    s1 = []
    for m in range(1, r + 1):
        for t in range(theta):
            sigma = Fr(2 * t + 1, 2)
            rows = [[M(theta + i, sigma + l) for l in range(m)] for i in range(m)]
            s1.append((m, sigma, det_frac(rows)))
    tri_ok = True
    for m in range(1, r + 1):
        v = [x for (mm, sg, x) in s1 if mm == m and sg == Fr(2 * theta - 1, 2)][0]
        prod = Fr(1)
        for l in range(m):
            prod *= M(theta + l, Fr(1, 2))
        tri_ok = tri_ok and (v == prod)
    check('S1(10,17) cross-check', all(x > 0 for (_, _, x) in s1) and tri_ok,
          '%d staircase values K_{m,17}(sigma..sigma+m-1), m <= 10: all > 0 = %s; at sigma = 33/2 equal to '
          'prod_l M_{17+l}(1/2) = %s (not needed under GLUING-AE section 7.2)'
          % (len(s1), all(x > 0 for (_, _, x) in s1), tri_ok))
    print('time %.1f s' % (time.time() - t0))
    print('EXPLORE R10: ' + ('ALL PASS' if not FAILS else 'FAIL ' + ','.join(FAILS)))
    return 0 if not FAILS else 1


if __name__ == '__main__':
    sys.exit(main())
