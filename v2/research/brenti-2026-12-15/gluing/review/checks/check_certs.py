"""Referee's independent re-certification of the finite inputs of Theorem 1 (G*(2,10) -> G*(3,9) -> G*(4,8) -> G*(5,7)).
Own B-splines (mybs.py, repeated integration), sympy Matrix determinants in the GLOBAL variable x, and
 * 1-D: W = (x-j)^al (x-j-1)^be Q, Q(j)Q(j+1) != 0, Q has NO real root in [j,j+1] (VCA root isolation,
   sympy Poly.intervals -- not Sturm, not Bernstein), plus the sign at the midpoint => W > 0 on (j,j+1);
   interior knots: W(j) > 0 computed from BOTH adjacent pieces and checked equal (C^{m-1} at knots).
 * 2-D (H_2 of (5,7)): own tensor Bernstein with de Casteljau subdivision in Fractions; diagonal cells
   divided by (x2-x1) and only boxes meeting the triangle {u<v} are kept.
usage: python3 -I -B check_certs.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from math import comb
import sympy as sp
from mybs import piece, Mder, x

def positive_on_open_unit(W, j):
    """True iff the univariate Poly W (in x) is > 0 on the open interval (j, j+1)."""
    if W.is_zero:
        return False
    Q = W
    lin0 = sp.Poly(x - j, x, domain='QQ'); lin1 = sp.Poly(x - j - 1, x, domain='QQ')
    while Q.eval(j) == 0:
        Q = Q.exquo(lin0)
    while Q.eval(j + 1) == 0:
        Q = Q.exquo(lin1)
    if Q.degree() >= 1 and Q.intervals(inf=j, sup=j + 1):
        return False
    return W.eval(sp.Rational(2 * j + 1, 2)) > 0

def wronskian(k, a, j):
    rows = [[(piece(a + i, j).diff((x, r)) if r else piece(a + i, j)).as_expr() for r in range(k)]
            for i in range(k)]
    return sp.Poly(sp.Matrix(rows).det(method='berkowitz'), x, domain='QQ')

def ect(m, a):
    ok = True
    for k in range(1, m + 1):
        Ws = [wronskian(k, a, j) for j in range(a)]
        for j in range(a):
            if not positive_on_open_unit(Ws[j], j):
                ok = False; print(f"  ECT({m},{a}) k={k}: not > 0 on ({j},{j+1})")
            if j >= 1:
                L, R = Ws[j - 1].eval(j), Ws[j].eval(j)
                if not (L == R and R > 0):
                    ok = False; print(f"  ECT({m},{a}) k={k}: knot {j}: left {L} right {R}")
    print(f"ECT({m},{a}) [W_k>0 on (0,{a}), k=1..{m}]:", "OK" if ok else "FAIL", flush=True)
    return ok

def hermite_consts(m, a, n0):
    # columns U_1^{(r)}(a), r = 0..n0-2, two-sided derivatives; check left == right
    cols = []
    for r in range(n0 - 1):
        colL = [Mder(a + i, a, r, 'L') for i in range(1, m)]
        colR = [Mder(a + i, a, r, 'R') for i in range(1, m)]
        assert colL == colR, ("derivative not continuous at a", m, a, r)
        cols.append(colL)
    return cols

def H1d(m, a, n0):
    """N = m - n0 = 1: H_{n0-1}(x) > 0 for x in (a, a+n0) non-integer."""
    assert m - n0 == 1
    cols = hermite_consts(m, a, n0)
    ok = True
    for j in range(a, a + n0):
        Mx = sp.Matrix([[cols[r][i] for r in range(n0 - 1)] + [piece(a + 1 + i, j).as_expr()] for i in range(m - 1)])
        H = sp.Poly(Mx.det(method='berkowitz'), x, domain='QQ')
        if not positive_on_open_unit(H, j):
            ok = False; print(f"  H_{n0-1}^({m},{a}) not > 0 on ({j},{j+1})")
    print(f"H_{n0-1}^({m},{a})(x), x in ({a},{a+n0}) non-integer:", "OK" if ok else "FAIL", flush=True)
    return ok

# ---------- 2-D Bernstein (Fractions) ----------
def to_bern(P, d1, d2):
    """P: dict (e1,e2)->Fr monomial coefficients on [0,1]^2 -> tensor Bernstein coefficient grid."""
    B = [[Fr(0)] * (d2 + 1) for _ in range(d1 + 1)]
    for (e1, e2), c in P.items():
        for k1 in range(e1, d1 + 1):
            f1 = Fr(comb(k1, e1), comb(d1, e1))
            for k2 in range(e2, d2 + 1):
                B[k1][k2] += c * f1 * Fr(comb(k2, e2), comb(d2, e2))
    return B

def casteljau(b):
    cur = list(b); L = [cur[0]]; R = [cur[-1]]
    for _ in range(len(b) - 1):
        cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
        L.append(cur[0]); R.append(cur[-1])
    return L, R[::-1]

def split_dir(B, axis):
    if axis == 0:
        cols = list(zip(*B))  # each column = coefficients along axis 0
        Ls, Rs = zip(*[casteljau(list(c)) for c in cols])
        return [list(r) for r in zip(*Ls)], [list(r) for r in zip(*Rs)]
    Ls, Rs = zip(*[casteljau(row) for row in B])
    return list(Ls), list(Rs)

def bern_positive(B, tri, depth_max=12):
    """Certify > 0 on the open unit square (tri=False) or on the open triangle {u<v} (tri=True)."""
    stack = [(B, Fr(0), Fr(1), Fr(0), Fr(1), 0)]
    leaves = 0
    while stack:
        b, u0, u1, v0, v1, d = stack.pop()
        if tri and u0 >= v1:
            continue  # box lies in {u >= v}
        flat = [c for row in b for c in row]
        if min(flat) >= 0 and max(flat) > 0:
            leaves += 1; continue
        if d >= depth_max:
            return False, (u0, v0)
        um, vm = (u0 + u1) / 2, (v0 + v1) / 2
        A, Bb = split_dir(b, 0)
        for bb, (lo, hi) in ((A, (u0, um)), (Bb, (um, u1))):
            C, D = split_dir(bb, 1)
            stack.append((C, lo, hi, v0, vm, d + 1)); stack.append((D, lo, hi, vm, v1, d + 1))
    return True, leaves

def H2d(m, a, n0):
    """N = 2: H_{n0-1}(x1,x2) > 0 for a<x1<x2, x1<a+n0, x2<a+n0+1, non-integer; unit cells."""
    assert m - n0 == 2
    cols = hermite_consts(m, a, n0)
    x1, x2, u, v = sp.symbols('x1 x2 u v')
    ok = True; nleaves = 0; ncells = 0
    for c1 in range(a, a + n0):
        for c2 in range(c1, a + n0 + 1):
            Mx = sp.Matrix([[cols[r][i] for r in range(n0 - 1)] +
                            [piece(a + 1 + i, c1).as_expr().subs(x, x1), piece(a + 1 + i, c2).as_expr().subs(x, x2)]
                            for i in range(m - 1)])
            H = sp.expand(Mx.det(method='berkowitz'))
            Hp = sp.Poly(H.subs({x1: c1 + u, x2: c2 + v}), u, v, domain='QQ')
            tri = (c1 == c2)
            if tri:
                q, r = sp.div(Hp, sp.Poly(v - u, u, v, domain='QQ'))
                assert r.is_zero
                Hp = q
            P = {mon: Fr(int(c.p), int(c.q)) for mon, c in zip(Hp.monoms(), Hp.coeffs())}
            d1 = max(e[0] for e in P); d2 = max(e[1] for e in P)
            good, info = bern_positive(to_bern(P, d1, d2), tri)
            ncells += 1
            if good:
                nleaves += info
            else:
                ok = False; print(f"  H_{n0-1}^({m},{a}) cell ({c1},{c2}) not certified near {info}")
    print(f"H_{n0-1}^({m},{a})(x1,x2) on {ncells} cells ({nleaves} Bernstein leaves):", "OK" if ok else "FAIL", flush=True)
    return ok

if __name__ == "__main__":
    res = []
    for (m, a) in [(2, 10), (3, 9), (4, 8), (5, 7)]:
        res.append(ect(m, a))
    res.append(H1d(4, 8, 3))   # (C) for G*(4,8): n0 = 3, N = 1
    res.append(H1d(5, 7, 4))   # (C) for G*(5,7): n0 = 4, N = 1
    res.append(H2d(5, 7, 3))   # (C) for G*(5,7): n0 = 3, N = 2
    print("ALL THEOREM-1 CERTIFICATES:", "OK" if all(res) else "FAIL")
