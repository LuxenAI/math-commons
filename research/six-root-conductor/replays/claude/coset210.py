"""Independent test of the d6-proof one-coset lemma at length six.

Claim under test (research/six-root-conductor/evidence/single-coset.md):
a shortest six-term presentation inside one coset of mu_210 has projective
stabilizer of order at most 8.

Method (different from the circular-gap enumeration in all_orders.cpp):
  * Orders of subgroups of (Z/210)^* divide 48, so "more than 8" means at
    least 12.  An abelian subgroup of Sym(6) has order at most 9, so a
    stabilizer of order >= 12 moves the presentation X to a different shortest
    presentation Y = rho^-1 t(X) of the same normalized sum.
  * By Lemma 2 of README.md, X - Y splits into balanced minimal vanishing
    blocks, and Y lies in the same coset of mu_210.  A block is a minimal
    vanishing sum of weight 2j <= 12 with primes in {2, 3, 5, 7}, so up to
    rotation by mu_210, X = D + C with D a j-term half of such a sum
    (j = 3, ..., 6) and C any multiset of 6 - j elements of mu_210.
  * The preimage of a stabilizer of order >= 12 in (Z/210)^* has index 1, 2,
    3 or 4, so it contains 17^4 = 151 (index 1, 2, 4) or 17^3 = 83 (index 3).
    Configurations failing both modular tests are discarded (one-sided).
  * Survivors get the modular count over all 48 units, then the exact
    stabilizer and the exact shortness test from core.py.

Prints the largest exact order found and every shortest configuration above 8.
"""

import sys
from collections import Counter
from itertools import combinations_with_replacement
from math import gcd

from core import RELS, canon, halves_all, in_mu, is_minimal, pg_order
from cyclo import DLOG1, ELL1, L0, PW1, lift_unit


def main():
    mu210 = [e for e in range(L0) if in_mu(e, 210)]
    t151, t83 = lift_unit(151, 210), lift_unit(83, 210)
    units = [lift_unit(t, 210) for t in range(1, 211) if gcd(t, 210) == 1]
    hv = {j: halves_all(j, (2, 3, 5, 7)) for j in (3, 4, 5, 6)}
    print("shortest halves in mu_210 by size:", {j: len(v) for j, v in hv.items()}, flush=True)
    seen, hist, above = set(), Counter(), []
    visited = prefilter = 0
    for j, hs in hv.items():
        for D in hs:
            for C in combinations_with_replacement(mu210, 6 - j):
                X = list(D) + list(C)
                visited += 1
                g = sum(PW1[e] for e in X) % ELL1
                if g == 0:
                    continue  # handled exactly below only if it survives; zero sums are not shortest
                inv = pow(g, ELL1 - 2, ELL1)
                ok = False
                for t in (t151, t83):
                    if sum(PW1[(t * e) % L0] for e in X) % ELL1 * inv % ELL1 in DLOG1:
                        ok = True
                        break
                if not ok:
                    continue
                prefilter += 1
                cnt = sum(1 for t in units
                          if sum(PW1[(t * e) % L0] for e in X) % ELL1 * inv % ELL1 in DLOG1)
                if cnt < 12:
                    continue
                key = canon(X)
                if key in seen:
                    continue
                seen.add(key)
                order, M, mem = pg_order(list(key))
                if not is_minimal(list(key)):
                    continue
                hist[order] += 1
                if order > 8:
                    above.append((order, M, key))
        print(f"  after j = {j}: visited {visited}, passed prefilter {prefilter}, "
              f"exact shortest orders {dict(sorted(hist.items()))}", flush=True)
    print("configurations visited:", visited)
    print("shortest configurations with exact stabilizer > 8:", len(above))
    for a in above[:20]:
        print("  ", a)
    print("largest exact stabilizer among shortest survivors:", max(hist) if hist else "none above the filter")
    sys.exit(1 if above else 0)


if __name__ == "__main__":
    main()
