"""Second independent check of strict ECT (nested Wronskians W_k > 0 on the open interval (0,a)) by exact
Sturm root counting (sympy count_roots) instead of Bernstein coefficients. Per unit piece j (x=j+u, u in [0,1]):
  no root of W_k in the open interval (0,1), W_k(1/2) > 0, and W_k > 0 at every interior knot x=j (1<=j<=a-1).
Usage: python3 indep_sturm.py m a [m a ...]"""
import sys
import sympy as sp
from indep_verify import Mpiece, bareiss, u
def ect_sturm(m, a):
    ok = True
    for k in range(1, m + 1):
        for j in range(a):
            rows = []
            for i in range(k):
                p = Mpiece(a + i, j, u)
                rows.append([p.diff((u, r)) if r > 0 else p for r in range(k)])
            W = bareiss(rows)
            if W.is_zero: ok = False; print(f"  W_{k} identically 0 on piece {j}"); continue
            n_closed = W.count_roots(0, 1)
            n_open = n_closed - (1 if W.eval(0) == 0 else 0) - (1 if W.eval(1) == 0 else 0)
            good = n_open == 0 and W.eval(sp.Rational(1, 2)) > 0
            if j >= 1: good = good and W.eval(0) > 0
            if not good: ok = False; print(f"  ECT({m},{a}) Sturm FAIL k={k} piece {j}: open roots={n_open}")
    print(f"ECT({m},{a}) on (0,{a}) [Sturm]:", "VERIFIED" if ok else "FAILED", flush=True)
    return ok
args = list(map(int, sys.argv[1:]))
for t in range(0, len(args), 2): ect_sturm(args[t], args[t + 1])
