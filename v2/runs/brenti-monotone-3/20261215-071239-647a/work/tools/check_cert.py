"""Independent checker for cert/bspline_V.json (sympy, exact rationals).
Recomputes V on every unit cell from the truncated-power formula for B-splines,
verifies the stated divisors divide V exactly, and recomputes Bernstein
coefficients of the quotient on every listed box; checks boxes tile [0,1]^3."""
import json, itertools, sys
import sympy as sp
from fractions import Fraction as Fr
u = sp.symbols('u0:3'); y = sp.Symbol('y')
def M(q, a):
    # cardinal B-spline of order q (density of sum of q uniforms) on [a,a+1), as poly in y=local+a
    if a < 0 or a >= q: return sp.Integer(0)
    return sp.Rational(1, sp.factorial(q-1))*sum((-1)**j*sp.binomial(q, j)*(y-j)**(q-1) for j in range(a+1))
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'cert/bspline_V.json'))
assert d['theta'] == '1/6'
# check the listed local pieces agree
for q, pcs in d['bspline_pieces_local'].items():
    for a, coeffs in pcs.items():
        q_, a_ = int(q), int(a)
        p = sp.Poly(sp.expand(M(q_, a_).subs(y, y + a_)), y)
        mine = [p.coeff_monomial(y**e) for e in range(q_)]
        assert [sp.Rational(c) for c in coeffs] == mine, (q, a)
cells = {tuple(c['cell']): c for c in d['cells']}
assert set(cells) == set(itertools.combinations_with_replacement(range(6), 3))
worst = None
for a, c in sorted(cells.items()):
    t = [a[k] + u[k] for k in range(3)]
    F = sp.Matrix(3, 3, lambda i, k: M(4+i, a[k]).subs(y, t[k]))
    G = sp.Matrix(3, 3, lambda i, k: t[k]*M(3+i, a[k]).subs(y, t[k])/(3+i))
    V = sp.expand(F.det(method='berkowitz') - G.det(method='berkowitz')/6)
    # required divisors: pairs in same cell
    need = sorted([i, j] for i in range(3) for j in range(i+1, 3) if a[i] == a[j])
    assert sorted(c['divisors']) == need, a
    D = sp.Integer(1)
    for i, j in need: D *= (u[j] - u[i])
    if c['zero']:
        assert V == 0, a; continue
    Q, R = sp.div(sp.Poly(V, *u), sp.Poly(sp.expand(D), *u))
    assert R.is_zero, a
    dg = [Q.degree(v) for v in u]
    assert dg == c['degrees'], (a, dg, c['degrees'])
    # boxes must tile [0,1]^3: total volume 1 and pairwise interiors disjoint
    boxes = [[(sp.Rational(lo), sp.Rational(hi)) for lo, hi in b['box']] for b in c['boxes']]
    vol = sum((b[0][1]-b[0][0])*(b[1][1]-b[1][0])*(b[2][1]-b[2][0]) for b in boxes)
    assert vol == 1, a
    for b in boxes: assert all(0 <= lo < hi <= 1 for lo, hi in b)
    for b1, b2 in itertools.combinations(boxes, 2):
        assert any(max(b1[k][0], b2[k][0]) >= min(b1[k][1], b2[k][1]) for k in range(3)), a
    for b, bb in zip(boxes, c['boxes']):
        v = sp.symbols('v0:3')
        P = sp.Poly(sp.expand(Q.as_expr().subs({u[k]: b[k][0] + (b[k][1]-b[k][0])*v[k] for k in range(3)}, simultaneous=True)), *v)
        coef = dict(zip(P.monoms(), P.coeffs()))
        mn = None
        for J in itertools.product(*(range(dd+1) for dd in dg)):
            s = sum(cf*sp.prod([sp.binomial(J[k], I[k])/sp.binomial(dg[k], I[k]) for k in range(3)])
                    for I, cf in coef.items() if all(I[k] <= J[k] for k in range(3)))
            mn = s if mn is None else min(mn, s)
        assert mn >= 0, (a, b, mn)
        assert mn == sp.Rational(bb['min_bernstein']), (a, b, mn, bb['min_bernstein'])
    print(a, 'ok', len(boxes))
print('ALL CELLS OK')
