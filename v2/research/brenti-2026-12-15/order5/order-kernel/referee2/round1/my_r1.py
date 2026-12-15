#!/usr/bin/env python3
"""Referee-2 exact check of the representation R1 (section 2.4), written independently.

D_m(n,k) = prod_{i<m} (n+i+1)! * int_{s_0<...<s_{m-1}} K_{m,a0}(s) G_{p,k}(s) ds,  p = n+2-a0,
K = det[M_{a0+i}(s_l)]_{i,l},  G = det[M_p(k+1+j-s_l)]_{l,j}.

The integral is computed exactly: the integrand is a polynomial on every product of open unit
cells, and on a run of equal cells the ordered region is a simplex, integrated iteratively.
Pieces of M_q come from the truncated-power formula.  Uses sympy Poly over QQ.
"""
import sys
from fractions import Fraction as Fr
from math import comb, factorial
from itertools import combinations_with_replacement
import sympy as sp

def piece(q, c):
    """coefficients (in u) of M_q(c+u) for u in (0,1)."""
    co = [Fr(0)] * q
    if 0 <= c < q:
        for i in range(c + 1):
            w = Fr((-1) ** i * comb(q, i), factorial(q - 1))
            for k in range(q):
                co[k] += w * comb(q - 1, k) * (c - i) ** (q - 1 - k)
    return co

E = {(0, 0): 1}
for n in range(1, 40):
    for k in range(n + 1):
        E[(n, k)] = (k + 1) * E.get((n - 1, k), 0) + (n - k + 1) * E.get((n - 1, k - 1), 0)

def Dm(m, n, k):
    return sp.Matrix(m, m, lambda i, j: E.get((n + i, k + j), 0)).det()

def r1(m, a0, n, k):
    p = n + 2 - a0
    assert p >= 1
    u = sp.symbols('u0:%d' % m)
    def poly(co, x):
        return sum(sp.Rational(c.numerator, c.denominator) * x ** e for e, c in enumerate(co))
    D = a0 + m - 2
    total = sp.Rational(0)
    for cells in combinations_with_replacement(range(D + 1), m):
        Kmat = sp.Matrix(m, m, lambda i, l: poly(piece(a0 + i, cells[l]), u[l]))
        # M_p(k+1+j-s) with s=c+u: = M_p((k+j-c) + (1-u))
        Gmat = sp.Matrix(m, m, lambda l, j: poly(piece(p, k + j - cells[l]), 1 - u[l]))
        if all(x == 0 for x in Kmat) or all(x == 0 for x in Gmat):
            continue
        gd = sp.expand(Gmat.det(method='berkowitz'))
        if gd == 0:
            continue
        kd = sp.expand(Kmat.det(method='berkowitz'))
        if kd == 0:
            continue
        f = sp.expand(kd * gd)
        if f == 0:
            continue
        # integrate: runs of equal cells are ordered simplices
        l = 0
        order = []
        while l < m:
            e = l
            while e < m and cells[e] == cells[l]:
                e += 1
            order.append(list(range(l, e)))
            l = e
        for grp in order:
            for idx, l in enumerate(grp):
                upper = u[grp[idx + 1]] if idx + 1 < len(grp) else 1
                f = sp.integrate(f, (u[l], 0, upper))
        total += f
    lhs = Dm(m, n, k)
    rhs = sp.prod([sp.factorial(n + i + 1) for i in range(m)]) * total
    return lhs, sp.nsimplify(rhs)

cases = [(2, 1, 0, 0), (2, 1, 3, 1), (2, 1, 4, 4), (2, 2, 3, 2),
         (3, 4, 3, 0), (3, 4, 3, 3), (3, 4, 5, 2), (3, 4, 6, 6), (3, 1, 2, 1), (3, 2, 1, 0), (3, 3, 4, 2),
         (4, 5, 4, 0), (4, 5, 4, 4), (4, 5, 6, 3)]
if len(sys.argv) > 1:
    cases = [tuple(int(x) for x in c.split(':')) for c in sys.argv[1:]]
ok = True
for (m, a0, n, k) in cases:
    lhs, rhs = r1(m, a0, n, k)
    st = 'EQUAL' if lhs == rhs else 'DIFFER'
    ok &= lhs == rhs
    print('(m,a0,n,k)=(%d,%d,%d,%d) p=%d  D_m=%s  R1=%s  %s' % (m, a0, n, k, n + 2 - a0, lhs, rhs, st), flush=True)
print('ALL R1 CASES EQUAL' if ok else 'R1 MISMATCH')
