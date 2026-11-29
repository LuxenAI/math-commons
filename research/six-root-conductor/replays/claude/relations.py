"""All minimal vanishing sums of at most 12 roots of unity, up to rotation.

Independent generation (no table is imported).  By Mann (1965, Theorem 1) a
minimal vanishing sum of k roots of unity, rotated so that one term is 1, has
all terms of squarefree order dividing the product of the primes <= k.  For
k <= 12 that product is 2310, so it suffices to search mu_2310.

Recursion on the largest prime p of a squarefree modulus m = p*m'.  Write each
term as zeta_p^i * w with w in mu_m'.  Since 1, zeta_p, ..., zeta_p^(p-2) are
linearly independent over Q(mu_m'), the sum vanishes if and only if the p
partial sums s_i (one for each class i in Z/p) are all equal.
  * If s = 0, minimality forces a single nonempty class: a rotation of a
    minimal vanishing sum in mu_m'.
  * If s != 0, every class is nonempty.  For p >= 7 and weight <= 12 at least
    two classes are singletons, so after rotation s = 1 and each class is {1}
    or a set S with 1 not in S and S + {-1} a minimal vanishing sum in mu_m'.
    Such a sum is automatically minimal (proved in the README).
  * For p = 5 and p = 3 the classes live in mu_6 and mu_2 and are enumerated
    by brute force, with an exact minimality test.

Output: relations.json with every class (canonical exponent tuple) by weight.
"""

import json
import sys
from itertools import combinations, combinations_with_replacement, product

from cyclo import (L0, MINUS_ONE, canon, exact_zero, from_comp, has_vanishing_subsum,
                   hsum, primes_used, root_p)

W = 12


def rotations_containing_minus_one(rel):
    out = set()
    for v in set(rel):
        rot = tuple(sorted((e - v + MINUS_ONE) % L0 for e in rel))
        lst = list(rot)
        lst.remove(MINUS_ONE)
        if 0 not in lst:
            out.add(tuple(sorted(lst)))
    return out


def in_mu(e, m):
    return all(e % p == 0 for p in (2, 3, 5, 7, 11) if m % p)


def min_mu2():
    return {canon([0, MINUS_ONE])}


def min_small_prime(p, mprime, prev, maxpart):
    """s != 0 classes for p in {3, 5}: brute force over classes in mu_mprime."""
    rels = set(prev)
    mu = [e for e in range(L0) if in_mu(e, mprime)]
    groups = {}
    for size in range(1, maxpart + 1):
        for ms in combinations_with_replacement(mu, size):
            if has_vanishing_subsum(list(ms), proper=False):
                continue
            groups.setdefault(hsum(ms), []).append(ms)
    zp = [root_p(p, i) for i in range(p)]
    cands = set()
    for key, reps in groups.items():
        reps.sort(key=len)

        def rec(i, acc, weight):
            if i == p:
                exps = [(zp[j] + w) % L0 for j, part in enumerate(acc) for w in part]
                assert exact_zero(exps)
                cands.add(canon(exps))
                return
            for r in reps:
                if weight + len(r) + (p - 1 - i) > W:
                    break
                rec(i + 1, acc + [r], weight + len(r))
        rec(0, [], 0)
    for c in cands:
        if not has_vanishing_subsum(list(c)):
            rels.add(c)
    return rels


def min_large_prime(p, mprime_rels, mprime):
    """s != 0 classes for prime p in {7, 11}; classes are {1} or S with
    S + {-1} a minimal vanishing sum in mu_mprime."""
    options = [(0,)]
    for rel in mprime_rels:
        if len(rel) - 1 <= W - p + 1 and all(in_mu(e, mprime) for e in rel):
            for s in rotations_containing_minus_one(rel):
                options.append(s)
    options = sorted(set(options), key=lambda s: (len(s), s))
    zp = [root_p(p, i) for i in range(p)]
    rels = set()

    def rec(i, acc, extra):
        if i == p:
            exps = [(zp[j] + w) % L0 for j, part in enumerate(acc) for w in part]
            assert exact_zero(exps)
            rels.add(canon(exps))
            return
        for s in options:
            if extra + len(s) - 1 > W - p:
                break
            rec(i + 1, acc + [s], extra + len(s) - 1)
    rec(0, [], 0)
    return rels, options


def main():
    r2 = min_mu2()
    r6 = min_small_prime(3, 2, r2, W - 2)
    r30 = min_small_prime(5, 6, r6, W - 4)
    r210_new, opt7 = min_large_prime(7, r30, 30)
    r210 = set(r30) | r210_new
    r2310_new, opt11 = min_large_prime(11, r210, 210)
    allrels = set(r210) | r2310_new
    # independent re-verification of every relation
    for rel in allrels:
        assert exact_zero(list(rel)), rel
        assert not has_vanishing_subsum(list(rel)), rel
    by_w = {}
    for rel in allrels:
        by_w.setdefault(len(rel), []).append(rel)
    counts = {w: len(v) for w, v in sorted(by_w.items())}
    print("classes by weight:", counts)
    print("class options used for p=7:", len(opt7), " p=11:", len(opt11))
    for w in sorted(by_w):
        primes = {}
        for rel in by_w[w]:
            primes.setdefault(primes_used(rel), 0)
            primes[primes_used(rel)] += 1
        print(w, {"x".join(map(str, k)): v for k, v in sorted(primes.items())})
    with open("relations.json", "w") as f:
        json.dump({str(w): sorted(by_w[w]) for w in sorted(by_w)}, f)


if __name__ == "__main__":
    main()
