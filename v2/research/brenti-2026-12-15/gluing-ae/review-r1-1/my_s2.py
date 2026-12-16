# Referee: independent S2(10,17): D_m(n,k) = det(E(n+i,k+j))_{i,j<m} > 0 for 1<=m<=10, 0<=k<=n<=15.
# E(n,k) = A(n+1,k) by the explicit alternating-sum formula (not the recurrence); flint exact integer det.
from math import comb
import flint
def A(N, k):  # Eulerian number: permutations of [N] with k descents
    if k < 0 or (N > 0 and k > N - 1) or (N == 0 and k != 0): return 0
    return sum((-1) ** j * comb(N + 1, j) * (k + 1 - j) ** N for j in range(k + 1))
def E(n, k): return A(n + 1, k)
# sanity: brute force descents for small n
from itertools import permutations
for N in range(1, 7):
    cnt = [0] * N
    for p in permutations(range(N)):
        cnt[sum(1 for i in range(N - 1) if p[i] > p[i + 1])] += 1
    assert cnt == [A(N, k) for k in range(N)], N
n_vals = 0; bad = 0; minv = None
for m in range(1, 11):
    for n in range(0, 16):
        for k in range(0, n + 1):
            M = flint.fmpz_mat(m, m, [E(n + i, k + j) for i in range(m) for j in range(m)])
            d = M.det()
            n_vals += 1
            if d <= 0: bad += 1
print(f"S2(10,17) referee: {n_vals} values, nonpositive: {bad}")
print("MY S2: " + ("PASS" if bad == 0 and n_vals == 1360 else "FAIL"))
