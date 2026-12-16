"""Exact random test of the strict statement G*(5,7): K_{5,7}(s) > 0 for s in Omega° (0<s0<..<s4, s_l<7+l,
no s_l in {7,...,11}); configurations biased to Part B (points beyond 7) and clusters near 7."""
import random
from fractions import Fraction as F
from bs import K_exact
rng = random.Random(11); m, a = 5, 7
tested = nonpos = 0
for it in range(20000):
    nb = rng.randint(1, 4)          # number of points beyond 7
    n0 = m - nb
    h = F(1, 10 ** rng.randint(0, 3))
    below = sorted(set(F(7) - h * F(rng.randint(1, 10**4), 10**4) for _ in range(n0)))
    below = [x for x in below if x > 0]
    beyond = sorted(set(F(7) + F(rng.randint(1, 4 * 10**4 - 1), 10**4) for _ in range(nb)))
    s = below + beyond
    if len(s) != m: continue
    if any(s[l] >= a + l for l in range(m)) or any(x.denominator == 1 for x in beyond): continue
    tested += 1
    if K_exact(m, a, s) <= 0: nonpos += 1; print("NONPOSITIVE at", [str(x) for x in s])
print(f"Omega° Part-B configurations tested: {tested}, K<=0 found: {nonpos}")
