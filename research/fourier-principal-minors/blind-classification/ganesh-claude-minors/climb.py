#!/usr/bin/env python3
"""A search for index sets outside the dichotomy of README.md.

Z_105 = Z_15 x Z_7, C = {3, 5, 6, 9, 10, 12}.  Members: index sets K with C = T_s
of multiplicity one, 1 <= s <= 5 (fibres over C of size >= s + 1, one of size
s + 1; fibres outside C of size <= s, one of size s).  A member has a double
block if its fibres over C have s + 1 common elements and its fibres outside C
have a union of s elements.

For a member K let j(K) be the least order of a nonzero window coefficient over
the two charts above 7 (computed to order LMAX - 1; "none" if all vanish).  The
dichotomy says: a member without a double block has j(K) <= 5.

The script climbs: from a start member without a double block it evaluates a
batch of random neighbours without a double block (one element toggled in one
fibre, or one fibre replaced) and moves to one of largest j, accepting ties.
Starts are uniform members, and members obtained from a double block by one
toggle.  A member reaching j >= 6 would contradict the dichotomy; its minor is
then evaluated modulo a prime l = 1 (mod 105).

Usage: python3 climb.py PATH_TO_window_BINARY [RESTARTS_PER_LEVEL] [STEPS] [BATCH]
       defaults 6, 40, 64 (about ten minutes).
The window binary is that of the higher-order report.  Standard library only;
the random seed is fixed.
"""
import os
import random
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "higher-order", "ganesh-claude-minors"))
import ho_lib as ho  # noqa: E402

so = ho.so
M, Q, LMAX = 15, 7, 9
C = [3, 5, 6, 9, 10, 12]
OUT = [a for a in range(M) if a not in C]
BITS = [bin(m).count("1") for m in range(1 << Q)]


def member(K, s):
    over = [BITS[K[a]] for a in C]
    out = [BITS[K[a]] for a in OUT]
    return min(over) == s + 1 and max(out) == s


def double_block(K, s):
    common = (1 << Q) - 1
    for a in C:
        common &= K[a]
    union = 0
    for a in OUT:
        union |= K[a]
    return BITS[common] >= s + 1 and BITS[union] <= s


def random_member(rng, s):
    hi = [m for m in range(1 << Q) if BITS[m] >= s + 1]
    lo = [m for m in range(1 << Q) if BITS[m] <= s]
    while True:
        K = [rng.choice(hi) if a in C else rng.choice(lo) for a in range(M)]
        if member(K, s) and not double_block(K, s):
            return K


def near_double(rng, s):
    B = sum(1 << b for b in rng.sample(range(Q), s + 1))
    Bp = sum(1 << b for b in rng.sample(range(Q), s))
    K = [0] * M
    for i, a in enumerate(C):
        K[a] = B if i == 0 else B | sum(1 << b for b in range(Q) if rng.random() < 0.3)
    for i, a in enumerate(OUT):
        K[a] = Bp if i == 0 else Bp & sum(1 << b for b in range(Q) if rng.random() < 0.6)
    while True:
        N = neighbour(rng, K, s)
        if N is not None:
            return N


def neighbour(rng, K, s):
    N = K[:]
    a = rng.randrange(M)
    if rng.random() < 0.8:
        N[a] ^= 1 << rng.randrange(Q)
    else:
        N[a] = rng.randrange(1 << Q)
    return N if member(N, s) and not double_block(N, s) else None


def orders(binary, charts, sets):
    fibs = [{a: [b for b in range(Q) if K[a] >> b & 1] for a in range(M) if K[a]} for K in sets]
    per = [[next((j for j, x in enumerate(d) if x >= 0), LMAX) for d in ho.window_c(binary, ch, fibs, LMAX)] for ch in charts]
    return [min(t) for t in zip(*per)]


def main():
    binary = sys.argv[1]
    restarts = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    steps = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    batch = int(sys.argv[4]) if len(sys.argv) > 4 else 64
    rng = random.Random(105105)
    charts = so.charts(M, Q)
    mod = ho.ModN(M, Q)
    seen = {}
    worst = []
    evaluated = 0
    for s in range(1, 6):
        finals = []
        for r in range(restarts):
            K = random_member(rng, s) if r % 2 == 0 else near_double(rng, s)
            cur = orders(binary, charts, [K])[0]
            for _ in range(steps):
                cand = []
                while len(cand) < batch:
                    N = neighbour(rng, K, s)
                    if N is not None:
                        cand.append(N)
                vals = orders(binary, charts, cand)
                evaluated += len(cand)
                for N, v in zip(cand, vals):
                    seen[(s, v)] = seen.get((s, v), 0) + 1
                    if v >= 6:
                        worst.append((s, v, N))
                best = max(vals)
                if best >= cur:
                    K = rng.choice([N for N, v in zip(cand, vals) if v == best])
                    cur = best
            finals.append(cur)
        print("s = %d: least order reached at the end of each climb (even: uniform start, odd: start next to a double block): %s" % (s, finals))
        print("       members evaluated at this level by least order: %s" % ", ".join(
            "%s: %d" % ("none below %d" % LMAX if v == LMAX else v, c) for (t, v), c in sorted(seen.items()) if t == s))
    print("members evaluated: %d, none with a double block" % evaluated)
    print("members with all window coefficients of order <= 5 zero in both charts: %d" % len(worst))
    shown = set()
    for s, v, K in worst:
        key = tuple(K)
        if key in shown or len(shown) >= 8:
            continue
        shown.add(key)
        pts = [(a, b) for a in range(M) for b in range(Q) if K[a] >> b & 1]
        print("   s = %d, least order %s, minor modulo %d: %s; fibres %s" % (
            s, "none below %d" % LMAX if v == LMAX else v, mod.l, "nonzero" if mod.minor(pts) else "ZERO",
            {a: [b for b in range(Q) if K[a] >> b & 1] for a in range(M) if K[a]}))


if __name__ == "__main__":
    main()
