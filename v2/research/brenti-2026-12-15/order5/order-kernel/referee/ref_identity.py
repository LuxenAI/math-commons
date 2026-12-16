"""Exact check of the composition identity (R1):
   D_m(n,k) = prod_i (n+i+1)! * int_{s_0<...<s_{m-1}} K_{m,a0}(s) G(s) ds,
   G(s) = det[M_p(k+1+j-s_l)]_{l,j},  p = n+2-a0 >= 1,
with exact rational integration of the piecewise polynomial integrand over unit cells
(ordered simplices inside equal cells).  Standard library only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from itertools import permutations, combinations_with_replacement
from math import factorial
from refcore import PIECE, E, det_bareiss


def pmul(p, q):
    r = [Fr(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if x:
            for j, y in enumerate(q):
                r[i + j] += x * y
    return r


def pint(p):
    return [Fr(0)] + [x / (k + 1) for k, x in enumerate(p)]


def pev1(p):
    return sum(p, Fr(0))


def reflect(p):
    """coefficients of p(1-u)"""
    from math import comb
    r = [Fr(0)] * len(p)
    for k, c in enumerate(p):
        for i in range(k + 1):
            r[i] += c * comb(k, i) * (-1) ** i
    return r


def sign(perm):
    s = 1
    p = list(perm)
    for i in range(len(p)):
        while p[i] != i:
            j = p[i]
            p[i], p[j] = p[j], p[i]
            s = -s
    return s


def integral(m, n, k, a0):
    p = n + 2 - a0
    assert p >= 1
    D = a0 + m - 2
    perms = [(pp, sign(pp)) for pp in permutations(range(m))]
    total = Fr(0)
    for cells in combinations_with_replacement(range(D + 1), m):
        # A[i][l](u) = M_{a0+i}(c_l+u);  B[l][j](u) = M_p(k+1+j-c_l-u) = piece_{p, k+j-c_l}(1-u)
        A = [[PIECE[a0 + i].get(cells[l], [Fr(0)]) for l in range(m)] for i in range(m)]
        B = []
        for l in range(m):
            row = []
            for j in range(m):
                cc = k + j - cells[l]
                row.append(reflect(PIECE[p][cc]) if 0 <= cc < p else [Fr(0)])
            B.append(row)
        groups = []
        l = 0
        while l < m:
            e = l
            while e < m and cells[e] == cells[l]:
                e += 1
            groups.append(list(range(l, e)))
            l = e
        for (sg, ssg) in perms:
            for (tg, tsg) in perms:
                Pl = [pmul(A[sg[l]][l], B[l][tg[l]]) for l in range(m)]
                val = Fr(ssg * tsg)
                for g in groups:
                    q = [Fr(1)]
                    for l in g:          # iterated integral over 0<u_g0<u_g1<...<1
                        q = pint(pmul(q, Pl[l]))
                    val *= pev1(q)
                    if val == 0:
                        break
                total += val
    return total


def main():
    cases = [(2, 0, 0, 1), (2, 3, 1, 1), (2, 5, 5, 1), (2, 4, 0, 2), (2, 6, 2, 5),
             (3, 3, 0, 4), (3, 3, 3, 4), (3, 4, 1, 4), (3, 5, 2, 4), (3, 6, 6, 4), (3, 8, 3, 4),
             (3, 4, 2, 3), (3, 3, 1, 2),
             (4, 4, 0, 5), (4, 4, 4, 5), (4, 5, 2, 5), (4, 7, 3, 5)]
    for (m, n, k, a0) in cases:
        I = integral(m, n, k, a0)
        pref = 1
        for i in range(m):
            pref *= factorial(n + i + 1)
        Dm = det_bareiss([[E(n + i, k + j) for j in range(m)] for i in range(m)])
        ok = (pref * I == Dm)
        print('m=%d n=%d k=%d a0=%d p=%d : D=%s  prod*int=%s  %s' % (m, n, k, a0, n + 2 - a0, Dm, pref * I, 'EQUAL' if ok else 'MISMATCH'))
        assert ok


if __name__ == '__main__':
    main()
