"""Finite certificate: projective stabilizers of single-class configurations.

For a multiset X of n roots of unity, the projective stabilizer is
    PG(X) = { t in Gal(Q(mu_M)/Q) : t(sum X) is a root of unity times sum X },
where M is the lcm of the orders of the ratios of terms of X.  The README
reduces d(6) <= 12 to the values S(n) = max |PG(X)| over minimal n-term X in
the following finite families (all terms are exponents in Z/2310, see cyclo.py):

  (A) n = 6: X is a 6-term half of a minimal vanishing sum of type (R11:R3);
  (B) n = 4, 5, 6: X = D + C, where D is a j-term half (j >= 4) of a minimal
      vanishing sum of weight 2j whose primes include 7 and not 11, and C is
      any multiset of n - j roots in mu_210;
  (C) n = 1, ..., 6: every n-term multiset in mu_30.

Every membership t in PG(X) that is counted is confirmed in exact arithmetic.
A non-membership is decided modulo a prime l = 1 (mod 2310): if t(s)/s is not
a 2310-th root of unity modulo l, it is not one in Q(mu_2310) either.

Usage: python3 core.py  (writes core_results.json and prints a summary)
"""

import json
import sys
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import gcd

from cyclo import (DLOG1, ELL1, ELL2, L0, MINUS_ONE, PW1, PW2, canon, exact_equal, exact_zero,
                   lift_unit, primes_used, ratio_conductor)

with open("relations.json") as f:
    RELS = {int(w): [tuple(r) for r in v] for w, v in json.load(f).items()}


def phi(m):
    out = 1
    for p in (2, 3, 5, 7, 11):
        if m % p == 0:
            out *= p - 1
    return out


# ---------------------------------------------------------------- minimality

_PATTERNS = {}


def patterns(n):
    """Rotation classes (canonical forms) of sub-multisets S of minimal
    vanishing sums V with |V| <= 2n - 1 and |V|/2 < |S| <= n."""
    if n not in _PATTERNS:
        pats = set()
        for w, rels in RELS.items():
            if w > 2 * n - 1:
                continue
            for rel in rels:
                for a in range(w // 2 + 1, min(w, n) + 1):
                    for sub in combinations(rel, a):
                        pats.add(canon(sub))
        _PATTERNS[n] = pats
    return _PATTERNS[n]


def is_minimal(X):
    """True iff sum X is not a sum of fewer than |X| roots of unity.

    If Y is shorter, X - Y vanishes and splits into minimal vanishing sums;
    one of them has more terms from X (a) than from Y (b < a), so some
    sub-multiset S of X (|S| = a) is a rotation of a sub-multiset of a
    minimal vanishing sum of weight a + b <= 2|X| - 1 with a > (a + b)/2.
    Conversely such an S lets us replace a terms by b < a terms."""
    pats = patterns(len(X))
    n = len(X)
    seen = set()
    for mask in range(1, 1 << n):
        sub = tuple(sorted(X[i] for i in range(n) if mask >> i & 1))
        if len(sub) < 2 or sub in seen:
            continue
        seen.add(sub)
        if canon(sub) in pats:
            return False
    return True


# ---------------------------------------------------- projective stabilizer

def pg_members(X, modulus):
    """Units t mod `modulus` (a multiple of the ratio conductor, dividing L0)
    with t(sum X) = rho * sum X for a root of unity rho.  Returns a list of
    (t, k) with rho = z(k), each confirmed exactly."""
    g1 = sum(PW1[e] for e in X) % ELL1
    g2 = sum(PW2[e] for e in X) % ELL2
    out = []
    if g1 == 0:
        raise RuntimeError("sum vanishes modulo the first prime; use another prime")
    inv1 = pow(g1, ELL1 - 2, ELL1)
    for t in range(1, modulus + 1):
        if gcd(t, modulus) != 1:
            continue
        tl = lift_unit(t, modulus)
        s1 = sum(PW1[(tl * e) % L0] for e in X) % ELL1
        k = DLOG1.get(s1 * inv1 % ELL1)
        if k is None:
            continue
        s2 = sum(PW2[(tl * e) % L0] for e in X) % ELL2
        if s2 != PW2[k] * g2 % ELL2:
            continue
        if exact_equal([(tl * e) % L0 for e in X], [(k + e) % L0 for e in X]):
            out.append((t, k))
    return out


def pg_order(X):
    M = ratio_conductor(X)
    mem = pg_members(X, M if M > 2 else 1)
    return len(mem), M, mem


def fast_pg_count(X, ts):
    """Number of t in ts passing the modular test (an upper bound for the
    count over ts; equal to it once confirmed exactly)."""
    g1 = 0
    for e in X:
        g1 += PW1[e]
    g1 %= ELL1
    if g1 == 0:
        return None
    inv1 = pow(g1, ELL1 - 2, ELL1)
    c = 0
    for tl in ts:
        s1 = 0
        for e in X:
            s1 += PW1[(tl * e) % L0]
        if (s1 % ELL1) * inv1 % ELL1 in DLOG1:
            c += 1
    return c


# ------------------------------------------------------------- families

def in_mu(e, m):
    return all(e % p == 0 for p in (2, 3, 5, 7, 11) if m % p)


def halves(j, need_prime, forbid_prime):
    out = set()
    for rel in RELS.get(2 * j, []):
        ps = primes_used(rel)
        if need_prime not in ps or (forbid_prime and forbid_prime in ps):
            continue
        for D in combinations(rel, j):
            out.add(canon(D))
    return sorted(d for d in out if is_minimal(list(d)))


def halves_all(j, allowed):
    """Shortest j-term halves of minimal vanishing sums of weight 2j whose
    primes all lie in `allowed` (used by coset210.py)."""
    out = set()
    for rel in RELS.get(2 * j, []):
        if set(primes_used(rel)) <= set(allowed):
            for D in combinations(rel, j):
                out.add(canon(D))
    return sorted(d for d in out if is_minimal(list(d)))


def scan(family, Xs, level, threshold, results, n):
    """Exact |PG| for every minimal X whose modular count reaches threshold."""
    ts = [lift_unit(t, level) for t in range(1, level + 1) if gcd(t, level) == 1]
    best = 0
    seen = set()
    n_checked = 0
    for X in Xs:
        n_checked += 1
        c = fast_pg_count(X, ts)
        if c is None:
            if exact_zero(X):
                continue  # vanishing sum: not a shortest representation
            raise RuntimeError(("nonzero sum vanishes mod l", X))
        # c counts the t mod level that pass the modular test, so
        # c >= |PG| * phi(level) / phi(M) >= |PG| (a modular match may fail exactly)
        if c * 1 < threshold:
            continue
        key = canon(X)
        if key in seen:
            continue
        seen.add(key)
        order, M, mem = pg_order(list(key))
        if order < threshold or not is_minimal(list(key)):
            continue
        best = max(best, order)
        results.append({"family": family, "n": n, "X": list(key), "M": M,
                        "order": order, "members": mem})
    return best, n_checked


def family_C(n):
    mu30 = [e for e in range(L0) if in_mu(e, 30)]
    for rest in combinations_with_replacement(mu30, n - 1):
        yield [0] + list(rest)


def family_B(n, halves_by_j):
    mu210 = [e for e in range(L0) if in_mu(e, 210)]
    for j, hs in halves_by_j.items():
        if j > n:
            continue
        for D in hs:
            for C in combinations_with_replacement(mu210, n - j):
                yield list(D) + list(C)


def main():
    thresholds = {1: 1, 2: 1, 3: 4, 4: 6, 5: 12, 6: 8}
    results = []
    summary = {}
    hB = {j: halves(j, 7, 11) for j in (4, 5, 6)}
    hA = halves(6, 11, None)
    print("halves using 7 (minimal):", {j: len(v) for j, v in hB.items()},
          " halves of (R11:R3):", len(hA), flush=True)
    for n in range(1, 7):
        th = thresholds[n]
        bC, kC = scan("C", family_C(n), 30, th, results, n)
        line = {"C": [bC, kC]}
        if n >= 4:
            bB, kB = scan("B", family_B(n, hB), 210, th, results, n)
            line["B"] = [bB, kB]
        if n == 6:
            bA, kA = scan("A", (list(d) for d in hA), 66, th, results, n)
            line["A"] = [bA, kA]
        summary[n] = line
        print(n, line, flush=True)
    # every recorded configuration, grouped by n and order
    tally = Counter((r["n"], r["order"], r["family"]) for r in results)
    print("configurations at or above threshold (n, order, family): count")
    for k in sorted(tally):
        print("  ", k, tally[k])
    with open("core_results.json", "w") as f:
        json.dump({"thresholds": thresholds, "summary": summary,
                   "halves": {"B": {j: [list(d) for d in v] for j, v in hB.items()},
                              "A": [list(d) for d in hA]},
                   "at_threshold": results}, f)


if __name__ == "__main__":
    main()
