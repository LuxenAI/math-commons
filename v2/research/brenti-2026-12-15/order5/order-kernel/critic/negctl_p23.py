"""Negative control: kernel M_p(x - t) with real (non-integer) shifts t is not TN_3 for p = 2, 3.
Shows the integer-knot hypothesis in L4 is essential and that the minor test detects failures."""
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l4_check import Mscaled, all_minors
rng = random.Random(5)
for p in (2, 3):
    found = None
    Q = 256
    for trial in range(200000):
        c = rng.randrange(0, p * Q)
        xs = sorted(rng.sample(range(c - Q // 2, c + Q // 2), 3))
        ts = sorted(rng.sample(range(c - p * Q, c + Q), 3))
        Z = [[Mscaled(p, x - t, Q) for t in ts] for x in xs]
        d = all_minors(Z)[((0, 1, 2), (0, 1, 2))]
        if d < 0:
            found = (xs, ts, d)
            break
    print('p=%d:' % p, 'negative 3x3 minor at x=%r/%d, t=%r/%d (scaled det %d)' % (found[0], Q, found[1], Q, found[2]) if found else 'none found in 200000 trials')
