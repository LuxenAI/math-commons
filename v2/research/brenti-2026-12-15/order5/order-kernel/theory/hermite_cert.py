"""Certificates for the boundary Hermite determinants in the gluing argument for K_{m,a} (Part B).
U_1 = (M_{a+1},...,M_{a+m-1}), b0 = a.  For r+k = m-1:
   H_{r}(x_1..x_k) = det[ U_1(b0), U_1'(b0-), ..., U_1^{(r-1)}(b0-), U_1(x_1), ..., U_1(x_k) ].
k=1: exact Bernstein on unit pieces of x in (b0, a+m-1).
k=2: exact tensor Bernstein on unit cells c1<=c2 of (x1,x2), x1 in (b0, a+m-2), x2 in (x1, a+m-1);
     on diagonal cells divide by (x2-x1) first.  Bernstein coeffs >=0 and not all 0 => H>0 on open cell."""
import sys
from fractions import Fraction as F
from math import comb
from bs import piece, det_exact

def poly_eval(c, u):
    r = F(0)
    for e in reversed(range(len(c))): r = r * u + c[e]
    return r
def deriv_at_left(q, x0, r):
    # r-th derivative of M_q at x0 from the left: use piece x0-1 at u=1
    c = piece(q, x0 - 1)
    s = F(0)
    for e in range(r, q):
        ff = 1
        for t in range(r): ff *= (e - t)
        s += c[e] * ff
    return s
# ---- univariate / bivariate polynomial helpers (dict exponent->coef) ----
def piece_poly(q, j):  # coefficients in u (x=j+u)
    return list(piece(q, j))
def H1_poly(m, a, r, j):
    """H_r(x) with k=1 on piece x=j+u: linear combination of M_{a+i}(j+u) with cofactor coefficients."""
    rows = list(range(1, m))
    const = [[deriv_at_left(a + i, a, rr) for rr in range(r)] for i in rows]
    # expand along last column: sum_i (-1)^{idx+last} * minor * M_{a+i}(x)
    n = m - 1
    coef = [F(0)] * (a + m)
    for idx, i in enumerate(rows):
        minor = det_exact([const[t] for t in range(n) if t != idx]) if n > 1 else F(1)
        sgn = (-1) ** (idx + (n - 1))
        pc = piece_poly(a + i, j)
        for e, c in enumerate(pc): coef[e] += sgn * minor * c
    return coef
def bern1(p):
    d = len(p) - 1
    return [sum(p[i] * F(comb(k, i), comb(d, i)) for i in range(k + 1)) for k in range(d + 1)]
def cert1(m, a, r):
    out = []
    for j in range(a, a + m - 1):
        p = H1_poly(m, a, r, j)
        while len(p) > 1 and p[-1] == 0: p.pop()
        b = bern1(p)
        out.append((j, min(b) >= 0 and max(b) > 0, float(min(b)), float(max(b))))
    return out
def cert2(m, a, r, sub=1):
    """k=2: H(x1,x2) = sum over 2x2 minors (Laplace on last two columns)."""
    rows = list(range(1, m)); n = m - 1
    const = [[deriv_at_left(a + i, a, rr) for rr in range(r)] for i in rows]
    results = []
    import itertools
    for c1 in range(a, a + m - 2):
        for c2 in range(c1, a + m - 1):
            # polynomial in (u,v): x1=c1+u, x2=c2+v ; P[e1][e2]
            D = a + m
            P = [[F(0)] * D for _ in range(D)]
            for (p1, p2) in itertools.combinations(range(n), 2):
                comp = [t for t in range(n) if t not in (p1, p2)]
                minor = det_exact([const[t] for t in comp]) if comp else F(1)
                # Laplace sign: columns (r, r+1) in 0-based, rows p1,p2
                sgn = (-1) ** (p1 + p2 + r + r + 1)
                A1 = piece_poly(a + rows[p1], c1); A2 = piece_poly(a + rows[p2], c1)
                B1 = piece_poly(a + rows[p1], c2); B2 = piece_poly(a + rows[p2], c2)
                for e1, x in enumerate(A1):
                    for e2, y in enumerate(B2): P[e1][e2] += sgn * minor * x * y
                for e1, x in enumerate(A2):
                    for e2, y in enumerate(B1): P[e1][e2] -= sgn * minor * x * y
            diag = (c1 == c2)
            if diag:
                # divide by (v-u): P(u,v) antisymmetric; synthetic division in v treating u as parameter
                # represent as poly in v with coeffs poly in u: P = (v-u) Q
                Pv = [[P[e1][e2] for e1 in range(D)] for e2 in range(D)]  # Pv[e2] = poly in u
                Q = [[F(0)] * (D + 1) for _ in range(D)]
                rem = [row[:] + [F(0)] for row in Pv]
                for e2 in range(D - 1, 0, -1):
                    qcoef = rem[e2]           # Q[e2-1] = rem[e2]
                    Q[e2 - 1] = qcoef[:]
                    # rem[e2-1] += u * qcoef
                    for e1 in range(D):
                        rem[e2 - 1][e1 + 1] += qcoef[e1]
                    rem[e2] = [F(0)] * (D + 1)
                assert all(x == 0 for x in rem[0]), "not divisible"
                P = [[Q[e2][e1] for e2 in range(D)] for e1 in range(D + 1)]
            # trim and Bernstein (tensor) on [0,1]^2
            d1 = max([e1 for e1 in range(len(P)) if any(P[e1])] + [0])
            d2 = max([e2 for e1 in range(len(P)) for e2 in range(len(P[e1])) if P[e1][e2] != 0] + [0])
            Pm = [[P[e1][e2] if e2 < len(P[e1]) else F(0) for e2 in range(d2 + 1)] for e1 in range(d1 + 1)]
            # Bernstein: b[k1][k2] = sum_{i1<=k1,i2<=k2} P[i1][i2] C(k1,i1)/C(d1,i1) C(k2,i2)/C(d2,i2)
            mn, mx = None, None
            for k1 in range(d1 + 1):
                for k2 in range(d2 + 1):
                    s = F(0)
                    for i1 in range(k1 + 1):
                        f1 = F(comb(k1, i1), comb(d1, i1))
                        for i2 in range(k2 + 1):
                            if Pm[i1][i2]: s += Pm[i1][i2] * f1 * F(comb(k2, i2), comb(d2, i2))
                    mn = s if mn is None or s < mn else mn
                    mx = s if mx is None or s > mx else mx
            results.append(((c1, c2), diag, mn >= 0 and mx > 0, float(mn)))
    return results
if __name__ == "__main__":
    m, a = int(sys.argv[1]), int(sys.argv[2])
    r1 = m - 2   # k=1
    res = cert1(m, a, r1)
    print(f"(m,a)=({m},{a}) H_{r1}(x), x in ({a},{a+m-1}):", "ALL pieces Bernstein>=0" if all(t[1] for t in res) else res)
    if m >= 4:
        r2 = m - 3
        res2 = cert2(m, a, r2)
        okc = [t for t in res2 if t[2]]; bad = [t for t in res2 if not t[2]]
        print(f"(m,a)=({m},{a}) H_{r2}(x1,x2): {len(okc)} cells certified, {len(bad)} not:", bad)
