"""Exact check of (R1) for m=5, a0=7, via symmetrisation inside equal cells:
int_{ordered} K G = sum_cells prod_g (1/r_g!) * sum_sigma sgn(sigma) det[ int_0^1 A_{sigma(l),l} B_{l,j} du ]_{l,j}."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from itertools import permutations, combinations_with_replacement
from math import factorial
from refcore import PIECE, E, det_bareiss
from ref_identity import pmul, pint, pev1, reflect, sign


def integral(m, n, k, a0):
    p = n + 2 - a0
    D = a0 + m - 2
    perms = [(pp, sign(pp)) for pp in permutations(range(m))]
    total = Fr(0)
    for cells in combinations_with_replacement(range(D + 1), m):
        mult = Fr(1)
        for c in set(cells):
            mult /= factorial(cells.count(c))
        C = []   # C[l][i][j] = int_0^1 A_{i l}(u) B_{l j}(u) du
        for l in range(m):
            Cl = []
            for i in range(m):
                Ai = PIECE[a0 + i].get(cells[l], [Fr(0)])
                row = []
                for j in range(m):
                    cc = k + j - cells[l]
                    Bj = reflect(PIECE[p][cc]) if 0 <= cc < p else [Fr(0)]
                    row.append(pev1(pint(pmul(Ai, Bj))))
                Cl.append(row)
            C.append(Cl)
        s = Fr(0)
        for (sg, ssg) in perms:
            rows = [C[l][sg[l]] for l in range(m)]
            if any(all(x == 0 for x in r) for r in rows):
                continue
            s += ssg * det_bareiss(rows)
        total += mult * s
    return total


if __name__ == '__main__':
    for (m, n, k, a0) in [(5, 6, 0, 7), (5, 6, 6, 7), (5, 8, 3, 7), (4, 6, 2, 5), (3, 5, 1, 4)]:
        I = integral(m, n, k, a0)
        pref = 1
        for i in range(m):
            pref *= factorial(n + i + 1)
        Dm = det_bareiss([[E(n + i, k + j) for j in range(m)] for i in range(m)])
        print('m=%d n=%d k=%d a0=%d p=%d : D=%s prod*int=%s %s' % (m, n, k, a0, n + 2 - a0, Dm, pref * I,
              'EQUAL' if pref * I == Dm else 'MISMATCH'))
