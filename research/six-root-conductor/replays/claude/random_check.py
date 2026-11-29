"""Randomized stress test of the whole bound outside mu_2310 (not part of the proof).

Draws 6-term multisets X of 2520-th roots of unity (2520 = 8*9*5*7, so terms
of order 4, 8 and 9 occur, which the finite certificate never sees directly).
Each X is built from rotated halves of minimal vanishing sums, Galois orbits
and random roots, which is where large stabilizers come from.  For each X the
script computes |PG(X)| and, for every twist eps in mu_2520, the true index
|Gal(Q(zeta_N)/Q(eps * sum X))| with N the lcm of the orders of eps*X.  Any X
with |PG(X)| > 12 is tested for minimality; a shortest one would contradict
the theorem.  Usage: python3 random_check.py [samples] [seed]
"""

import json
import random
import sys
from collections import Counter
from math import gcd

N = 2520
PRIMES = (2, 3, 5, 7)


def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


ELL = N * (2 ** 50 // N) + 1
while not is_prime(ELL):
    ELL += N
G = next(pow(h, (ELL - 1) // N, ELL) for h in range(2, 10 ** 6)
         if all(pow(pow(h, (ELL - 1) // N, ELL), N // p, ELL) != 1 for p in PRIMES))
PW = [pow(G, e, ELL) for e in range(N)]
DLOG = {x: e for e, x in enumerate(PW)}
ELL2 = N * (2 ** 47 // N) + 1
while not is_prime(ELL2):
    ELL2 += N
G2 = next(pow(h, (ELL2 - 1) // N, ELL2) for h in range(2, 10 ** 6)
          if all(pow(pow(h, (ELL2 - 1) // N, ELL2), N // p, ELL2) != 1 for p in PRIMES))
PW2 = [pow(G2, e, ELL2) for e in range(N)]


def from_cyclo(e):
    """Convert cyclo.py's exponent (product of zeta_p^(e mod p)) to zeta_2520."""
    assert e % 11 == 0
    k = sum((e % p) * (N // p) for p in PRIMES)
    return k % N


with open("relations.json") as f:
    RELS = [[from_cyclo(e) for e in r] for w, v in json.load(f).items() for r in v
            if all(e % 11 == 0 for e in r)]


def order(e):
    return N // gcd(e, N)


def lcm(a, b):
    return a * b // gcd(a, b)


def sums_equal(a, b):
    return (sum(PW[e] for e in a) - sum(PW[e] for e in b)) % ELL == 0 and \
           (sum(PW2[e] for e in a) - sum(PW2[e] for e in b)) % ELL2 == 0


def pg(X):
    """Projective stabilizer order (modular test with two primes)."""
    M = 1
    for x in X:
        M = lcm(M, order((x - X[0]) % N))
    g = sum(PW[e] for e in X) % ELL
    if g == 0:
        return None, M
    inv = pow(g, ELL - 2, ELL)
    cnt = 0
    for t in range(1, M + 1):
        if gcd(t, M) != 1:
            continue
        tl = next(s for s in range(t, 10 ** 6, M) if gcd(s, N) == 1)
        k = DLOG.get(sum(PW[(tl * e) % N] for e in X) % ELL * inv % ELL)
        if k is not None and sums_equal([(tl * e) % N for e in X], [(k + e) % N for e in X]):
            cnt += 1
    return cnt, M


def index_with_twist(X, eps):
    Y = [(e + eps) % N for e in X]
    Nn = 1
    for y in Y:
        Nn = lcm(Nn, order(y))
    base = sum(PW[e] for e in Y) % ELL
    c = 0
    for t in range(1, Nn + 1):
        if gcd(t, Nn) == 1:
            tl = next(s for s in range(t, 10 ** 6, Nn) if gcd(s, N) == 1)
            if sum(PW[(tl * e) % N] for e in Y) % ELL == base:
                c += 1
    return c, Nn


def sample(rng):
    X = []
    while len(X) < 6:
        r = rng.random()
        room = 6 - len(X)
        if r < 0.45:
            rel = rng.choice(RELS)
            if len(rel) % 2 or len(rel) // 2 > room:
                continue
            half = rng.sample(rel, len(rel) // 2)
            eps = rng.randrange(N)
            X += [(e + eps) % N for e in half]
        elif r < 0.75:
            m = rng.choice([7, 9, 5, 8, 12, 21, 28, 36, 35, 63, 72])
            base = rng.choice([u for u in range(1, m) if gcd(u, m) == 1])
            units = [u for u in range(1, m) if gcd(u, m) == 1]
            sub = rng.choice(units)
            orbit, x = [], base
            while x not in orbit and len(orbit) < room:
                orbit.append(x)
                x = x * sub % m
            eps = rng.randrange(N)
            X += [((N // m) * o + eps) % N for o in orbit]
        else:
            X.append(rng.randrange(N))
    return X[:6]


def main():
    samples = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    hist = Counter()
    big = []
    for _ in range(samples):
        X = sample(rng)
        o, M = pg(X)
        if o is None:
            continue
        hist[o] += 1
        if o > 12:
            big.append((o, M, X))
    print("PG order histogram:", dict(sorted(hist.items())))
    print("samples with |PG| > 12 (must all be non-minimal):", len(big))
    # minimality test for the large ones: patterns from relations
    pats = set()
    from itertools import combinations
    for rel in RELS:
        w = len(rel)
        if w > 11:
            continue
        for a in range(w // 2 + 1, min(w, 6) + 1):
            for sub in combinations(rel, a):
                pats.add(tuple(sorted((e - sub[0]) % N for e in sub)))

    def canon(sub):
        return min(tuple(sorted((e - v) % N for e in sub)) for v in set(sub))
    cpats = {canon(p) for p in pats}

    def minimal(X):
        n = len(X)
        for mask in range(1, 1 << n):
            sub = [X[i] for i in range(n) if mask >> i & 1]
            if len(sub) >= 2 and canon(sub) in cpats:
                return False
        return True
    bad = [b for b in big if minimal(b[2])]
    print("shortest samples with |PG| > 12:", len(bad), bad[:3])
    # twist test: shortest samples with |PG| >= 6, forty random twists each
    best_index, tested, idx_hist = 0, 0, Counter()
    for _ in range(samples):
        X = sample(rng)
        o, M = pg(X)
        if o is None or o < 6 or not minimal(X):
            continue
        tested += 1
        for eps in rng.sample(range(N), 40):
            c, Nn = index_with_twist(X, eps)
            idx_hist[c] += 1
            best_index = max(best_index, c)
            assert c <= o, (X, eps, c, o)
    print("shortest samples with |PG| >= 6 tested with 40 twists each:", tested)
    print("twisted index histogram:", dict(sorted(idx_hist.items())))
    print("largest twisted index seen:", best_index)


if __name__ == "__main__":
    main()
