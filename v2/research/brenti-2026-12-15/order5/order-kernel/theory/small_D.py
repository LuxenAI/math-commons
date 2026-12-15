"""Exact check: D_m(n,k) > 0 for 1<=m<=5, 0<=k<=n<=20 (covers the finite range n<=5 and the
strictness exceptions k<=5, n<=14 of the a0=7 route)."""
from bs import eulerian, det_exact
E = eulerian(30)
def Ent(n, k): return E[n][k] if 0 <= k <= n else 0
bad = 0; cnt = 0
for m in range(1, 6):
    for n in range(0, 21):
        for k in range(0, n + 1):
            d = det_exact([[Ent(n + i, k + j) for j in range(m)] for i in range(m)])
            cnt += 1
            if not d > 0: bad += 1; print("NONPOSITIVE", m, n, k, d)
print(f"checked {cnt} contiguous minors D_m(n,k), 0<=k<=n<=20, m<=5: nonpositive = {bad}")
