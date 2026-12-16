"""Referee's exact check of Theorem G Step 3 (cluster limit at the knot a) and of the S-identity.
(1) Symbolic: S(tau) := sum_c (-1)^(c-1) tau_c^(a-1) V(z_{!=c}), z = -tau (columns in order c=1..n0),
    equals V(z) * h_{a-n0}(tau), for 1 <= n0 <= 5, n0 <= a <= n0+6.
(2) Exact in h: for several (m,a) with a >= m+1, every 1 <= n0 <= m-1 and rational x in the Omega range,
    K(a-h tau_1, ..., a-h tau_n0, x_1..x_N) is a polynomial in h (0 < h tau_1 < 1); all coefficients of
    h^k, k < e, vanish and the h^e coefficient equals S(tau) H_{n0-1}(x) / ((a-1)! prod_{k<=n0-2} k!),
    e = a-1 + C(n0-1,2).  Includes (m,a) where H can be negative (sign-agnostic identity check).
usage: python3 -I -B check_leadterm.py"""
import os, sys, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from mybs import piece, M, Mder, x

def V(z):
    p = sp.Integer(1)
    for i, j in itertools.combinations(range(len(z)), 2):
        p *= (z[j] - z[i])
    return p

def S_def(tau, a):
    n0 = len(tau)
    return sum((-1) ** c * tau[c] ** (a - 1) * V([-t for i, t in enumerate(tau) if i != c]) for c in range(n0))

def hcomplete(r, vars_):
    if r == 0:
        return sp.Integer(1)
    return sum(sp.Mul(*mon) for mon in itertools.combinations_with_replacement(vars_, r))

# (1) symbolic identity
for n0 in range(1, 6):
    T = sp.symbols(f't1:{n0+1}')
    for a in range(n0, n0 + 7):
        lhs = sp.expand(S_def(list(T), a))
        rhs = sp.expand(V([-t for t in T]) * hcomplete(a - n0, T))
        assert sp.expand(lhs - rhs) == 0, (n0, a)
print("S(tau) = V(z) h_{a-n0}(tau) symbolically for n0<=5, n0<=a<=n0+6: OK")

# (2) exact expansion in h
h = sp.Symbol('h')
rng = random.Random(2026)
def rand_x(a, n0, N):
    while True:
        xs = sorted(sp.Rational(rng.randint(1, 999), 1000) + rng.randint(a, a + n0 + N - 2) for _ in range(N))
        if len(set(xs)) == N and all(xs[r] < a + n0 + r for r in range(N)):   # x_{r+1} < a+n0+r (0-based r)
            return xs

cases = [(4, 8), (5, 7), (5, 6), (6, 7), (6, 8), (3, 4), (4, 5)]
count = 0
for (m, a) in cases:
    assert a >= m + 1
    for n0 in range(1, m):
        N = m - n0
        for trial in range(2):
            tau = sorted({sp.Rational(rng.randint(1, 60), 7) for _ in range(n0)}, reverse=True)
            if len(tau) < n0:
                continue
            xs = rand_x(a, n0, N)
            # matrix with polynomial entries in h
            rows = []
            for i in range(m):
                pc = piece(a + i, a - 1).as_expr()
                rows.append([sp.expand(pc.subs(x, a - h * t)) for t in tau] + [M(a + i, xr) for xr in xs])
            Kh = sp.Poly(sp.Matrix(rows).det(method='berkowitz'), h)
            e = a - 1 + (n0 - 1) * (n0 - 2) // 2
            coeffs = {mon[0]: c for mon, c in zip(Kh.monoms(), Kh.coeffs())}
            assert all(k >= e for k in coeffs), ("lower-order term present", m, a, n0, min(coeffs))
            Hcols = [[Mder(a + i, a, r, 'L') for i in range(1, m)] for r in range(n0 - 1)]
            for r in range(n0 - 1):
                assert Hcols[r] == [Mder(a + i, a, r, 'R') for i in range(1, m)]
            Hx = sp.Matrix([[Hcols[r][i] for r in range(n0 - 1)] + [M(a + 1 + i, xr) for xr in xs] for i in range(m - 1)]).det()
            pk = sp.Mul(*[sp.factorial(k) for k in range(n0 - 1)])
            pred = S_def(tau, a) * Hx / (sp.factorial(a - 1) * pk)
            assert coeffs.get(e, 0) == pred, ("leading coefficient mismatch", m, a, n0)
            assert S_def(tau, a) == V([-t for t in tau]) * hcomplete(a - n0, tau) and S_def(tau, a) > 0
            count += 1
            print(f"(m,a)=({m},{a}) n0={n0} N={N}: lowest power h^{e} exact, coeff = S*H/((a-1)!prod k!), sign(H)={sp.sign(Hx)}", flush=True)
print(f"Step-3 leading-term identity: {count} exact cases OK")
