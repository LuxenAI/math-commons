"""Exact analysis of the fully confluent limit of K_{m,a}: all m points in one cell
coalescing at x.  Q -> W(x) = det[ M_{a+i}^{(t)}(x)/t! ]_{i,t<m}  (polynomial on each
unit cell [j,j+1]).  If W(x)<0 somewhere then K_{m,a}<0 for m distinct points near x.
We decide the sign of W exactly on every closed cell with sympy (rational root isolation).
usage: python3 wronskian.py mmax amax_offset
"""
import sys, json
import sympy as sp
from fractions import Fraction
from bsk import pieces_exact

u = sp.symbols('u')

def piece_poly(q, j):
    return sp.Poly(list(reversed([sp.Rational(c.numerator, c.denominator) for c in pieces_exact(q)[j]])), u)

def W_cell(m, a, j):
    rows = []
    for i in range(m):
        q = a + i
        if j >= q:
            rows.append([sp.Integer(0)] * m)
            continue
        p = piece_poly(q, j)
        r = []
        d = p
        for t in range(m):
            r.append(d.as_expr() / sp.factorial(t))
            d = d.diff(u)
        rows.append(r)
    M = sp.Matrix(rows)
    return sp.Poly(sp.expand(M.det(method='berkowitz')), u)

def min_on_cell(P):
    """exact sign info of P on [0,1]: returns (min value candidate as float, argmin as Rational/approx, negative?)"""
    if P.is_zero:
        return 0.0, None, (False, None)
    cands = [sp.Integer(0), sp.Integer(1)]
    dP = P.diff(u)
    if not dP.is_zero:
        for r in sp.Poly(dP, u).real_roots():
            # real_roots gives exact CRootOf / rationals
            rv = sp.N(r, 30)
            if 0 <= rv <= 1:
                cands.append(r)
    vals = [(sp.N(P.eval(c) if c.is_Rational else P.as_expr().subs(u, c), 30), c) for c in cands]
    mn = min(vals, key=lambda t: t[0])
    # exact negativity: does P have a sign change / negative value on [0,1]?
    neg = False
    # count roots in (0,1) and evaluate at rational test points between them
    roots = [sp.N(r, 40) for r in P.real_roots() if 0 <= sp.N(r, 40) <= 1]
    pts = sorted(set([0, 1] + [float(x) for x in roots]))
    tests = [sp.Integer(0), sp.Integer(1)]
    for x0, x1 in zip(pts[:-1], pts[1:]):
        tests.append(sp.Rational(x0 + x1).limit_denominator(10**12) / 2 if x1 > x0 else sp.Rational(x0).limit_denominator(10**12))
    for t in tests:
        if 0 <= t <= 1 and P.eval(t) < 0:
            neg = True
            negpt = t
            break
    return float(mn[0]), mn[1], (neg, negpt if neg else None)

if __name__ == '__main__':
    mmax = int(sys.argv[1]); off = int(sys.argv[2])
    for m in range(2, mmax + 1):
        for a in range(1, m + off + 1):
            negcells = []
            gmin = None
            for j in range(0, a + m - 1):
                P = W_cell(m, a, j)
                mn, am, (neg, negpt) = min_on_cell(P)
                if neg:
                    negcells.append((j, str(negpt), float(P.eval(negpt))))
                if gmin is None or mn < gmin[0]:
                    gmin = (mn, j, float(sp.N(am)) if am is not None else None)
            print(json.dumps({'m': m, 'a': a, 'neg_cells': negcells, 'min': gmin}), flush=True)
