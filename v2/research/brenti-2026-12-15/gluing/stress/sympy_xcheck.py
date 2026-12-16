r"""Independent-library cross-check (sympy bspline_basis, normalised B-spline with knots 0..q, which
equals the cardinal M_q) of the exact failing Wronskian values reported by neg_controls.py and of
two hunter K-witnesses.  Usage: python3 sympy_xcheck.py logs/neg_controls.json"""
import sys, json
import sympy as sp
from fractions import Fraction as F

X = sp.Symbol('x')
_cache = {}


def Msym(q):
    if q not in _cache:
        _cache[q] = sp.bspline_basis(q - 1, tuple(range(q + 1)), 0, X)
    return _cache[q]


def Mder(q, x, d):
    f = Msym(q)
    # x is non-integer, so exactly one closed-interval piece contains it
    piece = None
    for expr, cond in f.args:
        if bool(cond.subs(X, x)):
            piece = expr
            break
    if piece is None:
        return sp.Integer(0)
    return sp.diff(piece, X, d).subs(X, x)


rep = json.load(open(sys.argv[1]))
checked = 0
bad = 0
for w in rep['witnesses']:
    m, a = w['m'], w['a']
    if m > 8:
        continue
    f = w['failing_hypotheses_found'][-1]
    k, x = f['k'], sp.Rational(f['x'])
    Wm = sp.Matrix(k, k, lambda r, i: Mder(a + i, x, r))
    Wv = Wm.det(method='bareiss')
    ok = (F(str(Wv)) == F(f['W_k(x)']))
    checked += 1
    bad += (not ok)
    print(f"({m},{a}) W_{k}({x}) sympy={float(Wv):.6e} matches={ok}", flush=True)
    if m <= 6:
        s = [sp.Rational(v) for v in w['s']]
        Km = sp.Matrix(m, m, lambda i, l: Msym(a + i).subs(X, s[l]))
        Kv = Km.det(method='bareiss')
        okk = F(str(Kv)) == F(w['K'])
        bad += (not okk)
        print(f"   K witness sympy={float(Kv):.6e} matches={okk}", flush=True)
print('SYMPY XCHECK checked', checked, 'mismatches', bad)
