# Referee: count cells of the (C_ae) items of a chain (m, a) by DP; compare with GLUING-AE section 5 table
# and with the (unproved, unused) formula C(2N+n0-1,N) - C(2N+n0-1,N-1).
from math import comb
def ncells(b, n0, N):
    # nondecreasing c_1..c_N, b <= c_1, c_r <= b+n0+r-2 ; shift u_r = c_r - b in [0, n0+r-2]
    cnt = {u: 1 for u in range(0, n0 - 1 + 1)}  # r = 1: u_1 <= n0-1
    for r in range(2, N + 1):
        new = {}
        for u in range(0, n0 + r - 2 + 1):
            new[u] = sum(v for w, v in cnt.items() if w <= u)
        cnt = new
    return sum(cnt.values())
bad = 0
for m in range(3, 13):
    tot = 0; items = 0
    for mu in range(3, m + 1):
        for n0 in range(2, mu):
            N = mu - n0
            c = ncells(0, n0, N)
            f = comb(2 * N + n0 - 1, N) - comb(2 * N + n0 - 1, N - 1)
            if c != f: bad += 1
            tot += c; items += 1
    print(f"m={m}: items {items}, cells {tot}")
print("formula mismatches:", bad)
print("H^(10,17)_2 cells:", ncells(0, 2, 8))
