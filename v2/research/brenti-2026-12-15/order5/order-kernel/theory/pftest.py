"""Is the translation kernel M_b(s-t) TP_r in (t,s)?  random + clustered search, exact confirmation."""
import sys, random
import numpy as np
from fractions import Fraction as F
from bs import M_float, M_exact, det_exact
b, r = int(sys.argv[1]), int(sys.argv[2])
rng = random.Random(5)
best = (1e9, None)
for trial in range(20000):
    mode = trial % 3
    if mode == 0:
        t = sorted(rng.uniform(0, b) for _ in range(r)); s = sorted(rng.uniform(0, 2 * b) for _ in range(r))
    elif mode == 1:
        c = rng.uniform(0, 2 * b); h = 10 ** rng.uniform(-3, -0.5)
        t = sorted(rng.uniform(-h, h) for _ in range(r)); s = sorted(c + rng.uniform(-h, h) for _ in range(r))
    else:
        t = sorted(rng.choice([0, 0.5, 1]) * rng.random() + rng.randint(0, b) for _ in range(r))
        s = sorted(rng.uniform(0, 2 * b) for _ in range(r))
    A = np.array([[M_float(b, sl - tr) for sl in s] for tr in t])
    nr = np.abs(A).max(axis=1, keepdims=True); nc = np.abs(A).max(axis=0, keepdims=True)
    if (nr == 0).any() or (nc == 0).any(): continue
    v = np.linalg.det(A / nr / nc)
    if v < best[0]: best = (v, (t, s))
v, (t, s) = best
tr = [F(x).limit_denominator(10**7) for x in t]; sr = [F(x).limit_denominator(10**7) for x in s]
ex = det_exact([[M_exact(b, sl - tq) for sl in sr] for tq in tr])
print(f"b={b} r={r} min normalised det {v:.3e}; exact at rationalised point {float(ex):.3e}", t, s)
