"""Check the leading-term formula K(b0-h*tau (n0 pts), x) ~ h^e/((a-1)! prod k!) * S(tau) * H(x) for (m,a)=(5,7)."""
from fractions import Fraction as F
from math import factorial
import itertools
from bs import K_exact, M_exact, piece, det_exact
m, a = 5, 7
def leftderiv(q, x0, r):
    c = piece(q, x0 - 1); s = F(0)
    for e in range(r, q):
        ff = 1
        for t in range(r): ff *= (e - t)
        s += c[e] * ff
    return s
def H(n0, xs):
    cols = [[leftderiv(a + i, a, r) for i in range(1, m)] for r in range(n0 - 1)] + [[M_exact(a + i, x) for i in range(1, m)] for x in xs]
    return det_exact([[cols[c][i] for c in range(m - 1)] for i in range(m - 1)])
def V(z):
    p = F(1)
    for i, j in itertools.combinations(range(len(z)), 2): p *= (z[j] - z[i])
    return p
for n0, xs in [(4, [F(77, 10)]), (4, [F(97, 10)]), (3, [F(73, 10), F(99, 10)]), (3, [F(85, 10), F(103, 10)]), (2, [F(75,10), F(88,10), F(102,10)])]:
    tau = [F(n0 - r) for r in range(n0)]          # decreasing
    S = sum((-1) ** r * tau[r] ** (a - 1) * V([-t for i, t in enumerate(tau) if i != r]) for r in range(n0))
    Hx = H(n0, xs)
    e = a - 1 + (n0 - 1) * (n0 - 2) // 2
    pred_const = S * Hx / (factorial(a - 1) * prod if (prod := 1) else 1)
    pk = 1
    for k in range(n0 - 1): pk *= factorial(k)
    for h in [F(1, 100), F(1, 1000), F(1, 10000)]:
        pts = [a - h * t for t in tau] + xs
        Kv = K_exact(m, a, pts)
        pred = h ** e * S * Hx / (factorial(a - 1) * pk)
        print(f"n0={n0} x={[float(x) for x in xs]} h={float(h):.0e}: K={float(Kv):.4e} pred={float(pred):.4e} ratio={float(Kv/pred):.6f}")
