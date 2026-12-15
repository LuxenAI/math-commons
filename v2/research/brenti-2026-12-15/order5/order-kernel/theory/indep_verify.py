"""INDEPENDENT re-verification (sympy Poly arithmetic, truncated-power formula, Bareiss over QQ[u],
separately coded Bernstein transform) of every 1-D/2-D certificate used for K_{5,7} >= 0:
  ECT(5,7), ECT(4,8), ECT(3,9), ECT(2,10): nested Wronskians W_k>0 on (0,a)  (k<=m)
  H3 for (5,7) (3-fold node at 7, x in (7,11));  H2 for (4,8) (2-fold node at 8, x in (8,11));
  H2 for (5,7) (2-fold node at 7, (x1,x2): 7<x1<10, x1<x2<11).
"""
import sys
import sympy as sp
u, v = sp.symbols('u v')
def Mpiece(q, j, var):
    """M_q(j+var) on [j,j+1] via truncated powers: (1/(q-1)!) sum_{i<=j} (-1)^i C(q,i) (j+var-i)^(q-1)."""
    if j < 0 or j >= q: return sp.Poly(0, var, domain='QQ')
    e = sum((-1) ** i * sp.binomial(q, i) * (j + var - i) ** (q - 1) for i in range(j + 1)) / sp.factorial(q - 1)
    return sp.Poly(sp.expand(e), var, domain='QQ')
def bareiss(Mat):
    A = [row[:] for row in Mat]; n = len(A); sign = 1; prev = sp.Poly(1, *A[0][0].gens, domain='QQ')
    for k in range(n - 1):
        if A[k][k].is_zero:
            sw = next((r for r in range(k + 1, n) if not A[r][k].is_zero), None)
            if sw is None: return sp.Poly(0, *A[0][0].gens, domain='QQ')
            A[k], A[sw] = A[sw], A[k]; sign = -sign
        for i in range(k + 1, n):
            for jj in range(k + 1, n):
                num = A[i][jj] * A[k][k] - A[i][k] * A[k][jj]
                q, r = sp.div(num, prev)
                assert r.is_zero
                A[i][jj] = q
        prev = A[k][k]
    return A[n - 1][n - 1] * sign
def bern_coeffs_1d(P, var):
    d = P.degree()
    if d <= 0: return [P.eval(0)] if d == 0 else [sp.Integer(0)]
    # Bernstein via substitution: P(u) = sum_k b_k C(d,k) u^k (1-u)^(d-k);  b_k = sum_{i<=k} C(k,i)/C(d,i) a_i
    a = [P.coeff_monomial(var ** i) for i in range(d + 1)]
    return [sum(sp.binomial(k, i) / sp.binomial(d, i) * a[i] for i in range(k + 1)) for k in range(d + 1)]
def ect(m, a):
    ok = True
    for k in range(1, m + 1):
        for j in range(a):
            rows = []
            for i in range(k):
                p = Mpiece(a + i, j, u)
                rows.append([p.diff((u, r)) if r > 0 else p for r in range(k)])
            W = bareiss(rows)
            b = bern_coeffs_1d(W, u)
            good = min(b) >= 0 and max(b) > 0
            if j >= 1:
                good = good and W.eval(0) > 0       # value at interior knot j
            if not good:
                print(f"  ECT({m},{a}) FAIL k={k} piece {j}"); ok = False
    print(f"ECT({m},{a}) on (0,{a}):", "VERIFIED" if ok else "FAILED", flush=True)
    return ok
def leftderiv(q, x0, r):
    p = Mpiece(q, x0 - 1, u)
    return (p.diff((u, r)) if r > 0 else p).eval(1)
def H1(m, a):
    """r=m-2 fold node at a, one point x in (a, a+m-1)."""
    n = m - 1; r = m - 2; ok = True
    const = [[leftderiv(a + i, a, rr) for rr in range(r)] for i in range(1, m)]
    for j in range(a, a + m - 1):
        rows = [[sp.Poly(c, u, domain='QQ') for c in const[t]] + [Mpiece(a + 1 + t, j, u)] for t in range(n)]
        Hp = bareiss(rows)
        b = bern_coeffs_1d(Hp, u)
        if not (min(b) >= 0 and max(b) > 0): ok = False; print("  H1 fail piece", j)
    print(f"H_{r}(x) for ({m},{a}):", "VERIFIED" if ok else "FAILED", flush=True)
def H2(m, a):
    n = m - 1; r = m - 3; ok = True; cells = 0
    const = [[leftderiv(a + i, a, rr) for rr in range(r)] for i in range(1, m)]
    for c1 in range(a, a + m - 2):
        for c2 in range(c1, a + m - 1):
            rows = [[sp.Poly(c, u, v, domain='QQ') for c in const[t]] +
                    [sp.Poly(Mpiece(a + 1 + t, c1, u).as_expr(), u, v, domain='QQ'),
                     sp.Poly(Mpiece(a + 1 + t, c2, v).as_expr(), u, v, domain='QQ')] for t in range(n)]
            Hp = bareiss(rows)
            if c1 == c2:
                q, rem = sp.div(Hp, sp.Poly(v - u, u, v, domain='QQ'))
                assert rem.is_zero; Hp = q
            # tensor Bernstein
            d1 = Hp.degree(u); d2 = Hp.degree(v)
            coeff = {mon: c for mon, c in zip(Hp.monoms(), Hp.coeffs())}
            mn = None; mx = None
            for k1 in range(d1 + 1):
                for k2 in range(d2 + 1):
                    s = sum(coeff.get((i1, i2), 0) * sp.binomial(k1, i1) / sp.binomial(d1, i1) * sp.binomial(k2, i2) / sp.binomial(d2, i2)
                            for i1 in range(k1 + 1) for i2 in range(k2 + 1))
                    mn = s if mn is None or s < mn else mn; mx = s if mx is None or s > mx else mx
            cells += 1
            if not (mn >= 0 and mx > 0): ok = False; print("  H2 fail cell", c1, c2, mn)
    print(f"H_{r}(x1,x2) for ({m},{a}) on {cells} cells:", "VERIFIED" if ok else "FAILED", flush=True)
if __name__ == "__main__":
    for (m, a) in [(2, 10), (3, 9), (4, 8), (5, 7)]:
        ect(m, a)
    H1(4, 8); H1(5, 7); H2(5, 7)
