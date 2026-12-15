"""Exact Wronskian W_{m,a}(x) = det[M_{a+i}^{(r)}(x)]_{i,r<m} on each open interval (j,j+1).
On (j,j+1) every M_q is a polynomial, so W is a polynomial in u = x-j.
Necessary condition for K_{m,a} >= 0: W >= 0 on every interval.
Reports intervals where W takes negative values (exact via sympy real roots)."""
import sys
import sympy as sp
from bs import piece
u = sp.symbols('u')
def poly(q, j):
    c = piece(q, j)
    return sp.Poly(sum(sp.Rational(c[e].numerator, c[e].denominator) * u**e for e in range(q)), u)
def W(m, a, j):
    rows = []
    for i in range(m):
        p = poly(a + i, j).as_expr()
        rows.append([sp.diff(p, u, r) for r in range(m)])
    return sp.Poly(sp.expand(sp.Matrix(rows).det()), u)
def neg_region(P):
    if P.is_zero: return None
    rts = sorted(set([r for r in sp.real_roots(P) if 0 < r < 1]))
    pts = [sp.Integer(0)] + rts + [sp.Integer(1)]
    bad = []
    for x0, x1 in zip(pts, pts[1:]):
        mid = (x0 + x1) / 2
        v = P.eval(mid)
        if v < 0: bad.append((float(x0), float(x1), float(v)))
    return bad
m0, m1, a0, a1 = map(int, sys.argv[1:5])
for m in range(m0, m1 + 1):
    for a in range(a0, a1 + 1):
        negs = []
        for j in range(0, a + m - 1):
            P = W(m, a, j)
            b = neg_region(P)
            if b is None: continue
            for (x0, x1, v) in b: negs.append((j + x0, j + x1))
        print(f"m={m} a={a}: W<0 on {['(%.4f,%.4f)' % t for t in negs] if negs else 'nowhere'}", flush=True)
