"""Exact sign of the fully-confluent kernel W_{m,a}(x) = det[M_{a+i}^{(t)}(x)/t!] on every cell.
W on cell j is a polynomial in u=x-j; computed exactly by interpolation at rational nodes
(exact Fraction evaluation of Q_exact) and then checked for negativity with sympy real-root
isolation.  usage: wcell.py m a_lo a_hi"""
import sys, json
from fractions import Fraction as F
import sympy as sp
from bsk import Q_exact
u = sp.symbols('u')
def Wpoly(m, a, j):
    # degree bound: sum over rows of (deg) ... use sum_i (a+i-1) - sum_t t
    deg = sum(a + i - 1 for i in range(m)) - m * (m - 1) // 2
    deg = max(deg, 0)
    xs = [F(k, deg) if deg else F(0) for k in range(deg + 1)]
    ys = [Q_exact(m, a, (j,) * m, [x] * m)[0] for x in xs]
    P = sp.interpolate([(sp.Rational(x.numerator, x.denominator), sp.Rational(y.numerator, y.denominator)) for x, y in zip(xs, ys)], u)
    P = sp.Poly(P, u)
    # sanity check at an extra point
    xt = F(1, 3) + F(1, 1000)
    assert P.eval(sp.Rational(xt.numerator, xt.denominator)) == sp.Rational(*(lambda z: (z.numerator, z.denominator))(Q_exact(m, a, (j,) * m, [xt] * m)[0]))
    return P
def neg_info(P):
    if P.is_zero:
        return None
    rts = sorted(set([0.0, 1.0] + [float(r) for r in P.real_roots() if 0 <= float(r) <= 1]))
    tests = [sp.Integer(0), sp.Integer(1)] + [sp.Rational((x0 + x1) / 2).limit_denominator(10**9) for x0, x1 in zip(rts[:-1], rts[1:]) if x1 > x0]
    worst = None
    for t in tests:
        v = P.eval(t)
        if v < 0 and (worst is None or v < worst[1]):
            worst = (t, v)
    return worst
m = int(sys.argv[1]); alo, ahi = int(sys.argv[2]), int(sys.argv[3])
for a in range(alo, ahi + 1):
    negs = []
    for j in range(0, a + m - 1):
        P = Wpoly(m, a, j)
        w = neg_info(P)
        if w:
            negs.append({'cell': j, 'u': str(w[0]), 'W': float(w[1])})
    print(json.dumps({'m': m, 'a': a, 'negative_cells': negs}), flush=True)
