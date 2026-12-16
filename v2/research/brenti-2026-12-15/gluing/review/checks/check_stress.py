"""Exact random stress test of the conclusions G*(5,7) and G*(4,8) on Omega° (referee's B-splines):
mixtures of tiny s_0, integer below-points, two-sided clusters at a, beyond-points near the Omega bounds a+l
and near integers.  Reports the number of configurations with K <= 0 (expected 0).
usage: python3 -I -B check_stress.py"""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from check_gluing import Kf, in_omega_open
rng = random.Random(99)
def sample(m, a):
    pts = set()
    while len(pts) < m:
        t = rng.random()
        if t < 0.1: v = Fr(1, 10 ** rng.randint(2, 6)) * rng.randint(1, 9)
        elif t < 0.2: v = Fr(rng.randint(1, a - 1))
        elif t < 0.45: v = a + rng.choice([-1, 1]) * Fr(rng.randint(1, 999), 10 ** rng.randint(3, 6))
        elif t < 0.65: v = rng.randint(a, a + m - 2) + 1 - Fr(1, 10 ** rng.randint(2, 7))
        elif t < 0.75: v = rng.randint(a, a + m - 2) + Fr(1, 10 ** rng.randint(2, 7))
        else: v = Fr(rng.randint(1, 10 ** 5 * (a + m - 1) - 1), 10 ** 5)
        pts.add(v)
    return sorted(pts)
for (m, a, T) in [(5, 7, 4000), (4, 8, 2000), (3, 9, 1000)]:
    rows = list(range(a, a + m)); tested = bad = 0
    while tested < T:
        s = sample(m, a)
        if not in_omega_open(s, m, a): continue
        tested += 1
        if Kf(rows, s) <= 0:
            bad += 1; print("K<=0 at", [str(v) for v in s])
    print(f"G*({m},{a}) stress: {tested} configurations in Omega°, K<=0 in {bad}", flush=True)
