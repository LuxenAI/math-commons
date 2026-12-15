"""Turn an approximate negative configuration into a simple exact rational witness.
Given (m, a, cells pattern, u in [0,1]^m) where Q(u) < 0, produce sorted distinct rational
s with K_{m,a}(s) < 0 (exact), preferring small denominators.
"""
from fractions import Fraction as F
import itertools, math
from bsk import K_exact, Q_exact

def witnesses(m, a, pattern, u, maxden=10**7):
    """Try (1) rounding to k/d with increasing d; (2) spreading coincident group points by h."""
    s0 = [pattern[l] + float(u[l]) for l in range(m)]
    # strategy 1: rounding, keeping cell membership
    for d in itertools.chain(range(1, 101), [128, 200, 256, 500, 512, 1000, 1024, 10**4, 10**5, 10**6]):
        s = []
        ok = True
        for l in range(m):
            v = F(round(s0[l] * d), d)
            lo, hi = F(pattern[l]), F(pattern[l] + 1)
            if v < lo:
                v = lo
            if v >= hi:
                v = hi - F(1, d)
            s.append(v)
        s = sorted(s)
        if len(set(s)) < m:
            continue
        if K_exact(m, a, s) < 0:
            return s
    # strategy 2: group centres rounded, then spread with step h within each group
    groups = []
    l = 0
    while l < m:
        l2 = l
        while l2 + 1 < m and pattern[l2 + 1] == pattern[l]:
            l2 += 1
        groups.append((l, l2 + 1))
        l = l2 + 1
    for e in range(1, 12):
        h = F(1, 10 ** e)
        for dc in [1, 2, 4, 8, 10, 16, 100, 1000, 10**4, 10**5, 10**6]:
            s = []
            for (l0, l1) in groups:
                r = l1 - l0
                cen = F(round(sum(float(x) for x in u[l0:l1]) / r * dc), dc)
                # keep the spread inside the cell
                start = cen - h * (r - 1) / 2
                start = max(F(0), min(start, 1 - h * r))
                s += [pattern[l0] + start + h * t for t in range(r)]
            s = sorted(s)
            if len(set(s)) < m:
                continue
            if K_exact(m, a, s) < 0:
                return s
    return None
