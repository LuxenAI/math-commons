"""Sanity check (floating point, midpoint rule) of
   D_m(n,k) = prod_i (n+i+1)! * int_{s ordered} det[M_{a+i}(s_l)] det[M_p(k+1+j-s_l)] ds,  p=n+2-a,
for a few (m,n,k,a)."""
import itertools, math
import numpy as np
from bs import eulerian, M_float
E = eulerian(40)
def Ent(n, k): return E[n][k] if 0 <= k <= n else 0
def D(m, n, k):
    from bs import det_exact
    return det_exact([[Ent(n + i, k + j) for j in range(m)] for i in range(m)])
Mv = np.vectorize(M_float)
def integral(m, n, k, a, h):
    p = n + 2 - a
    lo, hi = 0.0, float(k + m)            # Col != 0 forces s_l <= k+1+l <= k+m ; K=0 for s_0<=0
    g = np.arange(lo + h / 2, hi, h)
    A = [Mv(a + i, g) for i in range(m)]               # A[i][idx]
    B = [Mv(p, k + 1 + j - g) for j in range(m)]       # B[j][idx]
    tot = 0.0
    for idx in itertools.combinations(range(len(g)), m):
        Km = np.linalg.det(np.array([[A[i][t] for t in idx] for i in range(m)]))
        if Km == 0: continue
        Cm = np.linalg.det(np.array([[B[j][t] for j in range(m)] for t in idx]))
        tot += Km * Cm
    return tot * h ** m * math.prod(math.factorial(n + i + 1) for i in range(m))
for (m, n, k, a, h) in [(2, 5, 2, 4, 0.01), (2, 7, 3, 5, 0.01), (3, 7, 2, 5, 0.04), (3, 9, 3, 6, 0.05)]:
    exact = D(m, n, k); approx = integral(m, n, k, a, h)
    print(f"m={m} n={n} k={k} a={a}: D={exact}  integral~{approx:.6g}  rel.err={abs(approx-float(exact))/float(exact):.2e}", flush=True)
