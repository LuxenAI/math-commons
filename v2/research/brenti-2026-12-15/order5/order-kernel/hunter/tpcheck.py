"""Independent exact evaluation of K_{m,a}(s) using the truncated-power formula
   M_q(x) = 1/(q-1)! * sum_{j=0}^{q} (-1)^j C(q,j) (x-j)_+^{q-1}   (q >= 2),
   M_1(x) = 1 if 0 <= x < 1 else 0,
and sympy's exact determinant (independent of bsk.py)."""
from fractions import Fraction as F
from math import comb, factorial
import sympy as sp

def M_tp(q, x):
    x = F(x)
    if q == 1:
        return F(1) if 0 <= x < 1 else F(0)
    if x <= 0 or x >= q:
        return F(0)
    s = F(0)
    for j in range(q + 1):
        y = x - j
        if y > 0:
            s += (-1) ** j * comb(q, j) * y ** (q - 1)
    return s / factorial(q - 1)

def K_tp(m, a, s):
    A = sp.Matrix(m, m, lambda i, l: sp.Rational(M_tp(a + i, s[l]).numerator, M_tp(a + i, s[l]).denominator))
    d = A.det(method='bareiss')
    return F(int(sp.numer(d)), int(sp.denom(d)))
