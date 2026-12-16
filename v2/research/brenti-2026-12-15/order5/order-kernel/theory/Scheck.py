from fractions import Fraction as F
import itertools
def V(z):
    p = F(1)
    for i, j in itertools.combinations(range(len(z)), 2): p *= (z[j] - z[i])
    return p
for a in (5, 7, 9):
    for n0 in (2, 3, 4):
        for tau in ([F(3), F(2), F(1)][:n0] if n0 <= 3 else [F(5), F(3), F(2), F(1, 2)], [F(7, 3), F(1), F(1, 2), F(1, 5)][:n0]):
            S = sum((-1) ** (r) * tau[r] ** (a - 1) * V([-t for i, t in enumerate(tau) if i != r]) for r in range(n0))
            print(a, n0, [str(t) for t in tau], "S>0" if S > 0 else f"S<=0 ({S})")
