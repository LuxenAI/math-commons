"""Referee re-check of the finite inputs (parts 2-4) with independent arithmetic (ref.py)."""
import sys, json
from collections import Counter
from itertools import combinations_with_replacement, combinations
from math import gcd
from ref import Cyc, euler_phi

# ---------- part 4: witnesses
for name, N, exps, want in [("w7", 1540, [55, 77, 495, 693, 1375, 140, 1400], 24),
                            ("w8", 1820, [65, 91, 585, 819, 1625, 140, 420, 1260], 36)]:
    F = Cyc(N)
    cond, idx, h = F.conductor_index(exps)
    pg = F.pg_order(exps)
    print(name, "conductor", cond, "index", idx, "|stab|", h, "|PG|, M =", pg, flush=True)
    # sanity: the five y-terms are 11*[5,7,45,63,125] resp 13*[...]
    f = N // 140
    assert sorted(exps[:5]) == sorted(f * e for e in [5, 7, 45, 63, 125])

# ---------- part 3: squares mod 11 plus three roots of mu_30, in N = 330
N = 330
F = Cyc(N)
QR = [1, 3, 4, 5, 9]
base = [30 * j for j in QR]           # zeta_11^j = zeta_330^(30 j)
mu30 = [11 * k for k in range(30)]    # zeta_30^k
def nonshort3(T):
    """complete test for <= 3 terms: cancelling pair, pair with ratio of order 3
    (sum is one root), three roots summing to 0, or 3 of the 5 vertices of a rotated R5
    (sum = minus the other two)."""
    reasons = []
    for a, b in combinations(T, 2):
        d = (a - b) % N
        if d == N // 2:
            reasons.append("pair w,-w")
        if d in (N // 3, 2 * N // 3):
            reasons.append("pair adds to one root")
    if len(T) == 3:
        ds = sorted(((x - T[0]) % N) for x in T)
        if ds == [0, N // 3, 2 * N // 3]:
            reasons.append("sum zero")
        if all(d % (N // 5) == 0 for d in ds) and len(set(ds)) == 3:
            reasons.append("3 of R5")
    return reasons
for n in (6, 7, 8):
    bound = {6: 12, 7: 24, 8: 36}[n]
    hist = Counter()
    bad = Counter()
    unexplained = []
    for extra in combinations_with_replacement(mu30, n - 5):
        X = base + list(extra)
        r = F.pg_order(X)
        hist[r[0]] += 1
        if r[0] > bound:
            rs = nonshort3(list(extra))
            if not rs:
                unexplained.append(X)
            bad[tuple(sorted(set(rs)))] += 1
    print("n =", n, "hist", dict(sorted(hist.items())), "above bound:", dict(bad), "unexplained:", unexplained, flush=True)
