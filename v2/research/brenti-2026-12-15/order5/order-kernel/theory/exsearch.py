"""Exact random search for negative K_{m,a}: configurations = unions of clusters
(random centres in (0,a+m-1), random multiplicities, log-uniform scales). Exact Fraction evaluation.
usage: exsearch.py m a N seed"""
import sys, random, time
from fractions import Fraction as F
from bs import K_exact
m, a, N, seed = map(int, sys.argv[1:5])
rng = random.Random(seed)
L = a + m - 1
neg = 0; zero = 0; first = None
t0 = time.time()
for it in range(N):
    # random composition of m into clusters
    k = rng.randint(1, m)
    cuts = sorted(rng.sample(range(1, m), k - 1)) if k > 1 else []
    mult = [b - a_ for a_, b in zip([0] + cuts, cuts + [m])]
    s = []
    for mu in mult:
        c = F(rng.randint(1, 4000 * L - 1), 4000)
        if rng.random() < 0.3:
            c = F(rng.randint(1, L - 1)) + F(rng.randint(-50, 50), 4000)  # near a knot
        h = F(1, 10 ** rng.randint(1, 4)) * F(rng.randint(1, 9))
        s += [c + h * j for j in range(mu)]
    s = sorted(s)
    if len(set(s)) < m or s[0] <= 0:
        continue
    v = K_exact(m, a, s)
    if v < 0:
        neg += 1
        if first is None: first = (s, v)
    elif v == 0:
        zero += 1
print(f"m={m} a={a} N={N}: negatives={neg} zeros={zero} time={time.time()-t0:.1f}s" + (f" first={[str(x) for x in first[0]]} K={float(first[1]):.3e}" if first else ""), flush=True)
