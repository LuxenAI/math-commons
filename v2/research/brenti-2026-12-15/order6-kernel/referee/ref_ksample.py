#!/usr/bin/env python3
"""Sanity checks (not proof steps): exact K_{6,8} at random and clustered ordered rational points is
>= 0, and the README's K_{6,7} witness is exactly negative (so a0 = 8 is not wasteful at a0 = 7)."""
import os, sys, random, time
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refspline import M, fdet

T0 = time.time()


def K(a, s):
    return fdet([[M(a + i, x) for x in s] for i in range(len(s))])


w = [Fr(4, 3), Fr(3, 2), Fr(5, 3), Fr(11, 6), Fr(2), Fr(13, 6)]
k67 = K(7, w)
assert k67 == Fr(-263466591261208422452131, 1844425453172130743527810942933614915832145510400000000), k67
print('[OK] K_{6,7}(4/3,3/2,5/3,11/6,2,13/6) = %s (matches README section 1), K_{6,8} there = %.3e'
      % (k67, float(K(8, w))))
rng = random.Random(20261216)
n = neg = 0
minpos = None
for trial in range(6000):
    mode = trial % 3
    if mode == 0:      # uniform in [0,13)
        s = sorted({Fr(rng.randint(0, 13 * 4096 - 1), 4096) for _ in range(6)})
    elif mode == 1:    # cluster of width h around a random centre in [0,4]
        c = Fr(rng.randint(0, 4 * 512), 512)
        h = Fr(1, rng.choice([8, 32, 128, 1024]))
        s = sorted({c + h * Fr(rng.randint(-1000, 1000), 1000) for _ in range(6)})
    else:              # partial cluster plus far points
        c = Fr(rng.randint(512, 3 * 512), 512)
        h = Fr(1, rng.choice([16, 256]))
        s = sorted({c + h * Fr(rng.randint(-1000, 1000), 1000) for _ in range(rng.randint(2, 5))} |
                   {Fr(rng.randint(0, 13 * 256 - 1), 256) for _ in range(3)})[:6]
    if len(s) < 6 or s[0] < 0:
        continue
    v = K(8, s)
    n += 1
    if v < 0:
        neg += 1
        print('NEGATIVE', s, v)
assert neg == 0
print('[OK] K_{6,8} >= 0 exactly at %d random ordered rational points (uniform, clustered, mixed)  wall %.1f s'
      % (n, time.time() - T0))
