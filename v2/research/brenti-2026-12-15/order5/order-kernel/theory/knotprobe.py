import sys, itertools
from fractions import Fraction as F
from bs import K_exact
m, a = int(sys.argv[1]), int(sys.argv[2])
h = F(1, 1000)
res = {}
for j in range(1, a + m - 1):
    for npos in range(1, m):
        t = [F(-(m - npos) + l) for l in range(m - npos)] + [F(l + 1) for l in range(npos)]
        s = [j + h * x for x in t]
        k = K_exact(m, a, s)
        print(f"m={m} a={a} knot={j} #right={npos} K={float(k):.3e}")
