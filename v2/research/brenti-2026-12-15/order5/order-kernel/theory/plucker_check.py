"""Exact check of the transposed three-term (Plucker) identity used in the gluing argument:
 [A|w i l][A'|w j] = [A|w i j][A'|w l] + [A|w j l][A'|w i],   A = orders a..a+m-1 (rows), A' = A minus first row,
 columns = sorted points, for random rational points (any positions)."""
import random
from fractions import Fraction as F
from bs import M_exact, det_exact
def K(rows, pts):
    pts = sorted(pts)
    return det_exact([[M_exact(q, x) for x in pts] for q in rows])
rng = random.Random(7)
bad = 0
for trial in range(300):
    m = rng.randint(3, 5); a = rng.randint(2, 8)
    A = list(range(a, a + m)); Ap = A[1:]
    pts = sorted(set(F(rng.randint(1, 1000 * (a + m - 1)), 1000) for _ in range(m + 1)))
    if len(pts) < m + 1: continue
    # choose i<j<l among pts, omega = rest (size m-2)
    i, j, l = sorted(rng.sample(pts, 3))
    w = [p for p in pts if p not in (i, j, l)][: m - 2]
    if len(w) < m - 2: continue
    lhs = K(A, w + [i, l]) * K(Ap, w + [j])
    rhs = K(A, w + [i, j]) * K(Ap, w + [l]) + K(A, w + [j, l]) * K(Ap, w + [i])
    if lhs != rhs: bad += 1
print("identity failures:", bad)
