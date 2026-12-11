"""Small-denominator obstruction for two asymmetric real-autocorrelation words.

Run with Python 3.12 and python-flint 0.9.0. The default run checks the
composite range and the least prime denominator in real-pair.md. For
additional verified supports use screen([[(q, 1)] for q in primes]).
"""
from collections import Counter
from functools import lru_cache
import gzip
from itertools import product
from math import prod
from pathlib import Path

from flint import fmpz, fmpz_mat

from binary import compatible, matches, partitions, shifts, verify_word
from jacobi53 import CHI, ELL, MOD, P, certified, coefficient, controls, root
from reflect import parameters
from sharp53 import BOUND as MINIMUM, primes
from short53 import short

LIMIT = 107*MINIMUM
LAGS = shifts(P)


def require(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def small_supports():
    """All surviving composite supports up to LIMIT, plus the minimum prime."""
    require(5**13 > LIMIT and all(pow(q, 13, P) != 1 for q in (2, 3)),
            "degree-13 coverage")
    qs = primes()
    require(len(qs) == 4110 and qs[0] == 107 and qs[-1] == MINIMUM
            and 107**5 > LIMIT, "small split primes")
    coeff = {}
    with gzip.open(Path(__file__).with_name("sharp53.txt.gz"), "rt", encoding="ascii") as src:
        for expected in qs:
            q, *v = map(int, next(src).split())
            require(q == expected, "missing prime")
            coeff[q] = coefficient(q, v)
        require(not src.read(), "extra certificate row")
    require([q for q in qs if not coeff[q]] == [MINIMUM], "single-prime check")
    counts = Counter()
    survivors = set()

    def visit(support, start, norm, value):
        for i in range(start, len(qs)):
            q = qs[i]
            if norm*q > LIMIT:
                break
            for j in (CHI if support else (1,)):
                if (q, P-j) in support:
                    continue
                if support and q == support[-1][0] and j < support[-1][1]:
                    continue
                new = support+((q, j),)
                total = (value+coeff[q]*CHI[j]) % MOD
                if len(new) > 1:
                    counts[len(new)] += 1
                    if total == 0:
                        # A repeated smallest rational prime may have several
                        # choices of the entry normalized to index 1.
                        survivors.add(min(
                            tuple(sorted((r, k*pow(t, -1, P) % P) for r, k in new))
                            for s, t in new if s == new[0][0]))
                if norm*q*q <= LIMIT:
                    visit(new, i, norm*q, total)

    visit((), 0, 1, 0)
    require(counts == Counter({2: 402704, 3: 172901, 4: 22151}) and len(survivors) == 64,
            "changed composite coverage")
    print("composite lists", dict(counts), "surviving orbits", len(survivors))
    return [((MINIMUM, 1),)]+sorted(survivors)


def mate_norm(d):
    """Determinant of 18 - sum d_s (zeta^s + zeta^-s) on the real field."""
    matrix = []
    for j in range(1, 27):
        a = [0]*27
        a[j] = 18
        for s, x in zip(LAGS, d):
            for k in ((j+s) % P, (j-s) % P):
                a[min(k, P-k)] -= x
        matrix.append([x-2*a[0] for x in a[1:]])
    return int(fmpz_mat(matrix).det())


@lru_cache(maxsize=None)
def mate_coefficient(q):
    require(q != ELL, "auxiliary prime in mate support")
    v = short(q, root(q))
    require(v is not None, f"missing generator at {q}")
    return coefficient(q, list(map(int, v)))


def mate_screen(d, stats):
    """Test the squarefree case directly and lift valuations for repeated factors."""
    n = mate_norm(d)
    if n <= 0:
        stats["nonpositive"] += 1
        return
    factors = {int(q): int(e) for q, e in fmpz(n).factor()}
    require(prod(q**e for q, e in factors.items()) == n and all(map(certified, factors)),
            f"unverified factors at {n}")
    if any(e != 1 or q % P not in (1, P-1) for q, e in factors.items()):
        from ideals53 import prefilter, candidates
        local = Counter()
        pre = prefilter(n, factors, local)
        tested = passed = 0
        if pre is not None:
            forced, split = pre
            for terms in candidates(n, forced, split, " ".join(map(str, d))):
                tested += 1
                if sum(t*CHI[j]*mate_coefficient(q) for q, j, t in terms) % MOD:
                    continue
                passed += 1
                result = compatible(terms)
                require(result is not None, f"uncertified mate phase {terms}")
                hit = next(partitions(*result, [17-2*x for x in d]), None)
                if hit is not None:
                    raise ArithmeticError(("possible paired word", verify_word(hit, d), d))
        stats["general patterns"] += tested
        stats["general phases"] += passed
        stats["general valuations"] += 1
        return
    if any(q % P == P-1 and q % 3 == 2 for q in factors):
        stats["inert"] += 1
        return
    split = sorted(q for q in factors if q % P == 1)
    if not split:
        stats["symmetric only"] += 1
        return
    coeff = []
    for q in split:
        z = root(q)
        j, = [i for i in range(1, 27)
              if (18-sum(x*(pow(z, i*s, q)+pow(z, -i*s, q))
                         for x, s in zip(d, LAGS))) % q == 0]
        coeff.append(CHI[j]*mate_coefficient(q))
    for t in product(*[(-1, 1) if q % 3 == 2 else (-1, 0, 1) for q in split]):
        if t <= tuple(-x for x in t):
            continue
        stats["mate patterns"] += 1
        require(sum(a*b for a, b in zip(t, coeff)) % MOD,
                f"unresolved mate at {n}, split primes {split}, signs {t}, profile {d}")
    stats["character"] += 1


def screen(supports, *, verbose=False):
    """Rule out nonsymmetric real mates for the supplied phase supports.

    Each support lists all (split prime q, numerator index j in 1..52)
    occurrences, with multiplicities. Use [[(q, 1)] for q in primes] for
    single primes. Caller establishes initial support coverage. Raise on a
    missing certificate, an unhandled mate factorization or an unresolved mate.
    """
    controls()
    _, _, *cosines = map(int, parameters(P).split())
    grid = [[cosines[k*s % P] for s in LAGS] for k in range(1, 27)]
    stats = Counter()
    for support in supports:
        support = tuple(support)
        require(support and all(1 <= j < P and (q, P-j) not in support for q, j in support),
                "empty or cancelled support")
        terms = [(q, min(j, P-j), 1 if j <= 26 else -1) for q, j in support]
        result = compatible(terms)
        require(result is not None, f"missing phase for {support}")
        zeros, ones = result
        stats["supports"] += 1
        total = passed = 0
        for masks in partitions(zeros, ones):
            total += 1
            v = [sum(matches(w, s) for w in masks)-17 for s in LAGS]
            require(sum(v) == 0 and all(x % 2 == 0 for x in v), "invalid real profile")
            d = [x//2 for x in v]
            err = sum(map(abs, d))
            if any(2*sum(x*y for x, y in zip(row, d))-err > 2*18*256 for row in grid):
                continue
            passed += 1
            mate_screen(d, stats)
        stats["partitions"] += total
        stats["spectral survivors"] += passed
        if verbose:
            print(support, len(zeros), len(ones), total, passed, flush=True)
    require(stats["spectral survivors"] == sum(stats[k] for k in
            ("inert", "symmetric only", "character", "nonpositive", "general valuations")), "unresolved rows")
    return stats


if __name__ == "__main__":
    result = screen(small_supports())
    print(dict(result))
    require(result == Counter({"supports": 65, "partitions": 30390,
                               "spectral survivors": 23, "inert": 12, "symmetric only": 3,
                               "character": 8, "mate patterns": 26}), "replay changed")
