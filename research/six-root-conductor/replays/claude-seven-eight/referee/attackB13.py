"""Case 1 of Theorem 8 at weight 14: every 7-term half of (R13:R3) plus one arbitrary root of mu_30030."""
import attackB
from attackB import *
from itertools import combinations
attackB.N = 30030
N = 30030
V = [(2310 * j) % N for j in range(1, 13)] + [5005, 25025]
d = {}
for e in V: d[e] = d.get(e, 0) + 1
assert exact_vanish(d, N)
def canon(X):
    return min(tuple(sorted((e - v) % N for e in X)) for v in set(X))
h7 = sorted({canon([V[i] for i in idx]) for idx in combinations(range(14), 7)})
print("7-term halves of (R13:R3) up to rotation:", len(h7), flush=True)
campaign("B-iv n=8 D7(13)+1", h7, 1, 24)
