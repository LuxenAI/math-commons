"""Exact counterexamples to K_{m,a}>=0.  For each (m,a) we give a rational point s (ordered) with K_{m,a}(s)<0.
Points: cluster x + h*(l-(m-1)/2) at a point x where the exact Wronskian is negative (wronsk3.py),
or the closure-lemma extensions (extra point near 0 or in the top interval)."""
from fractions import Fraction as F
from bs import K_exact
def clus(m, x, h, extra_left=None, extra_right=None):
    s = [x + h * (l - F(m - 1, 2)) for l in range(m)]
    if extra_left is not None: s = [extra_left] + s
    if extra_right is not None: s = s + [extra_right]
    return s
cases = [
 # (m, a, s)
 (3, 1, [F(99,100), F(3997,4000), F(119,100)]),
 (3, 2, [F(911,2000), F(3999,4000), F(841,800)]),
 (3, 3, clus(3, F(1001,1000), F(1,1000))),
 (4, 3, clus(4, F(1050,1000), F(1,1000))),
 (4, 4, clus(4, F(115,100), F(1,1000))),
 (5, 4, clus(5, F(125,100), F(1,1000))),
 (5, 5, clus(5, F(135,100), F(1,1000))),
 (5, 6, clus(5, F(1485,1000), F(1,100))),
 (6, 5, clus(5, F(1485,1000), F(1,100), extra_left=F(1,10**6))),     # closure: K_{6,5} ~ eps^4/4! K_{5,6}
 (6, 6, clus(6, F(15,10) + F(1,1000), F(1,1000))),
 (6, 7, clus(6, F(175,100), F(1,1000))),
 (7, 7, clus(7, F(2625,1000), F(1,1000))),
 (7, 10, clus(7, F(225,100), F(1,1000))),
 (8, 12, clus(8, F(25,10), F(1,1000))),
]
for m, a, s in cases:
    assert all(x < y for x, y in zip(s, s[1:])) and len(s) == m, (m, a)
    v = K_exact(m, a, s)
    print(f"K_{{{m},{a}}}(s) = {float(v):.4e}  {'NEG' if v < 0 else 'NOT NEGATIVE'}   s = {[str(x) for x in s]}", flush=True)
