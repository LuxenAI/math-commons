"""Check both-asymmetric real-autocorrelation pairs given first-word phases."""
from collections import Counter
from functools import lru_cache
from math import prod

from flint import fmpz, fmpz_mat

from binary import compatible, matches, partitions, shifts, verify_word
from characters59 import CHI, OUT, P, lattice
from factor53 import certified
from ideals59 import screen as ideal_screen
from jacobi59 import check
from reflect import parameters

LAGS = shifts(P)


def require(test, why):
    if not test:
        raise ArithmeticError(why)


def norm(profile):
    # Multiplication by the mate energy in the 29 real basis elements.
    table = []
    for j in range(1, 30):
        a = [0]*30
        a[j] = 20
        for s, x in zip(LAGS, profile, strict=True):
            for k in ((j+s) % P, (j-s) % P):
                a[min(k, P-k)] -= x
        table.append([x-2*a[0] for x in a[1:]])
    return int(fmpz_mat(table).det())


@lru_cache(maxsize=512)
def coordinates(q):
    v = lattice(q)
    require(v is not None, f"missing vector at {q}")
    return check(q, v)


def mate(profile, stats):
    n = norm(profile)
    if not 0 < n <= 20**29:
        return "size"
    require(n % P == 1, "norm residue")
    factors = {int(q): int(e) for q, e in fmpz(n).factor()}
    require(prod(q**e for q, e in factors.items()) == n and all(map(certified, factors)),
            f"unverified factors at {n}")
    row = "0 0 " + " ".join(map(str, profile))
    result = ideal_screen(n, factors, row, stats)
    if isinstance(result, str):
        return result
    recovered, patterns = result
    require(profile == recovered, "changed profile")
    target = [19-2*d for d in profile]
    count = 0
    for terms in patterns:
        if any(sum(t*CHI[j][i]*coordinates(q)[i] for q, j, t in terms) % m
               for i, m in enumerate(OUT)):
            continue
        count += 1
        stats["mate phase"] += 1
        pair = compatible(terms, P)
        require(pair is not None, f"missing mate phase for {terms}")
        zeros, ones = pair
        hit = next(partitions(zeros, ones, target, P), None)
        if hit is not None:
            raise ArithmeticError(("possible mate", verify_word(hit, profile, P), terms, profile))
    return "mate indicators" if count else "third character"


def screen(supports, verbose=False):
    _, _, *cosines = map(int, parameters(P).split())
    grid = [[cosines[k*s % P] for s in LAGS] for k in range(1, 30)]
    stats, outcomes = Counter(), Counter()
    for support in supports:
        require(support and all(0 < j < P and (q, P-j) not in support for q, j in support),
                "invalid support")
        terms = [(q, min(j, P-j), 1 if j <= 29 else -1) for q, j in support]
        result = compatible(terms, P)
        require(result is not None, f"uncertified phase for {support}")
        zeros, ones = result
        stats["supports"] += 1
        stats["no 19"] += not zeros
        stats["no 20 with 19"] += bool(zeros) and not ones
        total = passed = 0
        for masks in partitions(zeros, ones, P=P):
            total += 1
            v = [sum(matches(w, s, P) for w in masks)-19 for s in LAGS]
            require(sum(v) == 0 and all(x % 2 == 0 for x in v), "invalid profile")
            profile = [x//2 for x in v]
            err = sum(map(abs, profile))
            if any(2*sum(x*y for x, y in zip(row, profile))-err > 2*20*256 for row in grid):
                continue
            passed += 1
            outcomes[mate(profile, stats)] += 1
        stats["partitions"] += total
        stats["spectral survivors"] += passed
        if verbose:
            print(support, len(zeros), len(ones), total, passed, flush=True)
    require(stats["spectral survivors"] == sum(outcomes.values()), "unresolved profiles")
    print("statistics", dict(stats), "outcomes", dict(outcomes), flush=True)
    return stats, outcomes
