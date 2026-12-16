"""Sanity scan (not proof): exact K at clustered configurations, where float searches fail."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from refcore import K

rng = random.Random(99)
for (m, a) in [(3, 4), (4, 5), (5, 7)]:
    D = a + m - 2
    n = neg = 0
    mn = None
    for x16 in range(0, 16 * (D + 1)):
        x = Fr(x16, 16)
        for h in (Fr(1, 10), Fr(1, 100), Fr(1, 1000)):
            for _ in range(2):
                # cluster with random gaps, optionally one point pushed to a later cell
                g = [Fr(rng.randint(1, 9), 9) for _ in range(m - 1)]
                s = [x]
                for t in g:
                    s.append(s[-1] + h * t)
                if rng.random() < 0.3:
                    j = rng.randrange(1, m)
                    shift = rng.randint(1, 3)
                    s = s[:j] + [y + shift for y in s[j:]]
                v = K(m, a, s)
                n += 1
                if v < 0:
                    neg += 1
                    print('NEG', m, a, s, v)
    print('(m,a)=(%d,%d): %d clustered exact evaluations, negatives=%d' % (m, a, n, neg))
for (m, a) in [(3, 3), (4, 4), (5, 6)]:
    D = a + m - 2
    neg = 0
    n = 0
    for x16 in range(0, 16 * (D + 1)):
        x = Fr(x16, 16)
        for h in (Fr(1, 100), Fr(1, 1000)):
            s = [x + h * l for l in range(m)]
            n += 1
            if K(m, a, s) < 0:
                neg += 1
    print('control (m,a)=(%d,%d): equally spaced clusters, negatives=%d of %d' % (m, a, neg, n))
