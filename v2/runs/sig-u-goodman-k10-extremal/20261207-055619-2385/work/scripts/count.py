# Method A: vertex-by-vertex DP on multiset of residual degrees.
from functools import lru_cache
from itertools import combinations
from math import comb
@lru_cache(None)
def N(res):  # res: sorted tuple of residual degrees for labelled vertices
    if not res: return 1
    d, rest = res[0], res[1:]
    if d > len(rest) or d < 0: return 0
    tot = 0
    for S in combinations(range(len(rest)), d):
        new = list(rest)
        ok = True
        for i in S:
            new[i] -= 1
            if new[i] < 0: ok = False; break
        if ok: tot += N(tuple(sorted(new)))
    return tot
A = {}
for k in range(11):
    A[k] = N(tuple(sorted([5]*k + [4]*(10-k))))
total = sum(comb(10,k)*A[k] for k in range(11))
print(A); print("A total", total)

# Method B: edge-by-edge DP with full labelled degree vector, check closed vertices.
n=10
from collections import defaultdict
states = {tuple([0]*n): 1}
for i in range(n):
    for j in range(i+1, n):
        ns = defaultdict(int)
        for s, c in states.items():
            ns[s] += c
            if s[i] < 5 and s[j] < 5:
                t = list(s); t[i]+=1; t[j]+=1; ns[tuple(t)] += c
        states = ns
    states = {s:c for s,c in states.items() if s[i] in (4,5)}
print("B total", sum(states.values()))
