"""Near-diagonal minors D_m(n,n-d), d<=m-2, m<=5:  A_ij = E(n+i, d+i-j)  (symmetry E(N,K)=E(N,N-K)).
Rigorous dominant-term bound: D >= I*(1 - B(n)) with
 B(n) = sum_{sigma != id} prod_i ((t_i+1)/(d+1))^{n+i+1} (1+e_{t_i}(n+i)) / (1-e_d(n+i)),  t_i=d+i-sigma(i)>=0,
 e_t(N) = t (N+2)^t (t/(t+1))^{N+1}  (e_0=0),  |E(N,t)/(t+1)^{N+1} - 1| <= e_t(N)  (from GKP (6.38)).
Every summand is nonincreasing in n once e_t(N+1)<=e_t(N) (true for N>=8, t<=3), so B(N0)<1 => D>0 for n>=N0.
Also verifies the exact formula and positivity directly for n<=N0 (redundant with C4)."""
from fractions import Fraction as F
from itertools import permutations
from math import comb
from bs import eulerian, det_exact
def e(t, N):
    if t == 0: return F(0)
    return t * F(N + 2) ** t * F(t, t + 1) ** (N + 1)
def B(m, d, n):
    tot = F(0)
    for sg in permutations(range(m)):
        if list(sg) == list(range(m)): continue
        ts = [d + i - sg[i] for i in range(m)]
        if min(ts) < 0: continue
        term = F(1)
        for i, t in enumerate(ts):
            term *= F(t + 1, d + 1) ** (n + i + 1) * (1 + e(t, n + i)) / (1 - e(d, n + i))
        tot += term
    return tot
E = eulerian(80)
for m in range(2, 6):
    for d in range(0, m - 1):
        # find N0 by doubling then bisection on the predicate B<1 (B eventually decreasing)
        if d == 0:
            print(f"m={m} d=0: matrix unitriangular, D=1"); continue
        n = 8
        while not (e(d, n) < 1 and B(m, d, n) < 1): n *= 2
        lo, hi = 8, n
        while lo < hi:
            mid = (lo + hi) // 2
            if e(d, mid) < 1 and B(m, d, mid) < 1: hi = mid
            else: lo = mid + 1
        N0 = lo
        # exact check of small n (subset of C4)
        ok = all(det_exact([[E[nn + i][nn - d + j] if nn - d + j <= nn + i else 0 for j in range(m)] for i in range(m)]) > 0
                 for nn in range(d, min(N0, 75)))
        print(f"m={m} d={d}: B(n)<1 for n>={N0} (B({N0})={float(B(m,d,N0)):.3g});  N0+m-1={N0+m-1} <= 600: {N0+m-1<=600}; exact D>0 for d<=n<{min(N0,75)}: {ok}")
