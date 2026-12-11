"""Rule out every even-energy affine copy at length 53.

Compile affine53_even.cpp, then run this script with the binary's path.
Python 3.12 and python-flint 0.9.0. One process. An optional existing
Jacobi vector stream speeds up the search, but every vector used is checked.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
from subprocess import run

from flint import fmpz

from affine53_norm import matrix
from binary import compatible
from factor53 import certified
from ideals53 import places
from jacobi53 import CHI, MOD, coefficient, controls
from real_pair import mate_coefficient, mate_norm

P = 53
HASH = "c4a2383e9e24b3f2800b00f269833cb7c0aebe8a65cb11fd0f34a6212c917dfe"
SURVIVORS = (
    ((44203, 14, 1), (322219543, 10, -1)),
    ((106213, 26, 1), (69678571, 11, 1), (3202530937, 5, 1)),
    ((2333, 22, 1), (3499, 1, -1), (6361, 11, 1), (38732356541, 9, -1)),
    ((107, 3, 1), (1061, 11, -1), (1940465467495759, 2, 1)),
)


def need(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def profiles(binary):
    # Burnside cross-check of the number of sign-rotation representatives.
    ways = [1]+[0]*19
    for _ in range(13):
        ways = [sum(ways[j-i*i] for i in range(-4, 5) if i*i <= j) for j in range(20)]
    full = sum(ways)
    need(full == 221380721 and (full+13+12*3) == 26*8514645, "orbit control")
    inp = " ".join(str(x) for row in matrix() for x in row)+"\n"
    proc = run([str(binary.resolve())], input=inp, capture_output=True, text=True, check=True)
    need(proc.stderr.strip() == "leaves=19496765 canonical=8514645 profiles=5176", "wrong orbit coverage")
    need(sha256(proc.stdout.encode("ascii")).hexdigest() == HASH, "wrong profile stream")
    for row in proc.stdout.splitlines():
        a = list(map(int, row.split()))
        need(len(a) == 13 and sum(x*x for x in a) <= 19, "wrong profile")
        # The norm helper uses 18-D; it is conjugate to 18+D by u=23.
        yield [2*x for x in a]+[-2*x for x in a]


def options(d, stats):
    n = mate_norm(d)
    if not 0 < n <= 18**26:
        stats["norm range"] += 1
        return []
    need(n % (2**26) == 0, "input energy should be divisible by 2")
    m = n // 2**26
    if m % 2 == 0:
        stats["exponent of 2"] += 1
        return []
    factors = {int(q): int(v) for q, v in fmpz(m).factor()}
    need(prod(q**v for q, v in factors.items()) == m and all(map(certified, factors)), "factorization")
    if any(q % P not in (1, P-1) for q in factors):
        stats["odd prime degree"] += 1
        return []
    if any(q % P == P-1 and q % 3 == 2 and v % 2 for q, v in factors.items()):
        stats["inert parity"] += 1
        return []
    active = [place for q in sorted(factors) if q % P == 1 for place in places(q, factors[q], d)]
    ans = []
    for values in product(*(range(-v, v+1, 2 if q % 3 == 2 else 1) for q, _, v in active)):
        support = tuple((q, j, t) for (q, j, _), t in zip(active, values) if t)
        # Reflection of the complete word reverses all signed exponents.
        if not support or support[0][-1] < 0:
            continue
        r = prod(q**abs(t) for q, _, t in support)
        if r % 3 == 1:
            ans.append(support)
    stats["character inputs" if ans else "no possible phase"] += 1
    return ans


def check(binary, vectors):
    controls()
    stats = Counter()
    rows = [terms for d in profiles(binary) if (terms := options(d, stats))]
    primes = {q for terms in rows for support in terms for q, _, _ in support}
    coefficients = {}
    if vectors is not None:
        with vectors.open(encoding="ascii") as src:
            for line in src:
                q = int(line.split(None, 1)[0])
                if q in primes:
                    data = list(map(int, line.split()))
                    coefficients[q] = coefficient(q, data[1:])
    for q in sorted(primes-coefficients.keys()):
        coefficients[q] = mate_coefficient(q)  # verifies each generated vector
    kept = [support for terms in rows for support in terms
            if sum(t*CHI[j]*coefficients[q] for q, j, t in support) % MOD == 0]
    tested = sum(map(len, rows))
    print(dict(stats), flush=True)
    print("phase patterns", tested, "primes", len(primes), "character survivors", len(kept), flush=True)
    need(tuple(kept) == SURVIVORS, "unexpected class survivors")
    for support in kept:
        result = compatible(support)  # recovery miss is inconclusive
        need(result is not None, f"missing phase for {support}")
        zeros, _ = result
        print(support, "weight-17 indicators", len(zeros))
        need(not zeros, f"possible weight-17 indicator at {support}")
    return stats, tested, len(primes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--read-vectors", type=Path, help="optional ASCII lines q v0 ... v52; checked")
    args = parser.parse_args()
    stats, tested, prime_count = check(args.binary, args.read_vectors)
    expected = {"norm range": 179, "exponent of 2": 1, "odd prime degree": 1,
                "inert parity": 1908, "no possible phase": 480, "character inputs": 2607}
    need(stats == expected and (tested, prime_count) == (8297, 3477), "incomplete profile coverage")
