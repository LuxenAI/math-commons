"""Exact Wronskian W_{m,a}(x)=det[M_{a+i}^{(r)}(x)]_{i,r<m} on each open interval (j,j+1),
via exact evaluation at deg+1 rational points + Newton interpolation, then sympy real roots.
Reports sub-intervals where W<0 (necessary condition for K_{m,a}>=0 is W>=0)."""
import sys
from fractions import Fraction as F
import sympy as sp
from bs import piece, det_exact
from math import comb
def derivs(q, j, u, m):
    c = piece(q, j)  # coefficients of u^e
    out = []
    for r in range(m):
        s = F(0)
        for e in range(r, q):
            # d^r/du^r u^e = e!/(e-r)! u^{e-r}
            ff = 1
            for t in range(r): ff *= (e - t)
            s += c[e] * ff * u ** (e - r)
        out.append(s)
    return out
def Wval(m, a, j, u):
    return det_exact([derivs(a + i, j, u, m) for i in range(m)])
def Wpoly(m, a, j):
    d = m * (a - 1)
    xs = [F(k, d + 1) for k in range(d + 1)] if d > 0 else [F(1, 2)]
    ys = [Wval(m, a, j, x) for x in xs]
    x = sp.symbols('x')
    P = sp.interpolate(list(zip([sp.Rational(v.numerator, v.denominator) for v in xs],
                                [sp.Rational(v.numerator, v.denominator) for v in ys])), x)
    P = sp.Poly(P, x)
    # sanity: check at an extra point
    t = F(1, 7)
    assert P.eval(sp.Rational(1, 7)) == sp.Rational(Wval(m, a, j, t).numerator, Wval(m, a, j, t).denominator)
    return P
def negs(P):
    if P.is_zero: return 'zero'
    rts = sorted(set(r for r in sp.real_roots(P) if 0 < r < 1))
    pts = [sp.Integer(0)] + rts + [sp.Integer(1)]
    out = []
    for x0, x1 in zip(pts, pts[1:]):
        if P.eval((x0 + x1) / 2) < 0: out.append((x0, x1))
    return out
if __name__ == "__main__":
    m0, m1, a0, a1 = map(int, sys.argv[1:5])
    for m in range(m0, m1 + 1):
        for a in range(a0, a1 + 1):
            res = []
            zero = 0
            for j in range(0, a + m - 1):
                n = negs(Wpoly(m, a, j))
                if n == 'zero': zero += 1; continue
                res += ['(%.4f,%.4f)' % (j + float(x0), j + float(x1)) for x0, x1 in n]
            print(f"m={m} a={a}: W<0 on {res if res else 'nowhere'}" + (f"  [W==0 on {zero} intervals]" if zero else ''), flush=True)
