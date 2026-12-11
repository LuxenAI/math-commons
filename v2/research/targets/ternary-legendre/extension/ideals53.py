"""Screen every retained symmetric first word at 53 against an arbitrary mate.

Use --primes to write the required prime list, then --vectors to verify the
returned generators and apply the character obstruction. See split53.md.
"""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from math import prod
from pathlib import Path

from factor53 import certified, read_norms
from jacobi53 import CHI, ELL, MOD, P, coefficient, controls, root

# Deliberately keep the initial prime list reproducible under refinements.
BASE_RATIO = 2**26 + 1
BASE_DEN = 22802
RATIO = 79220757
DEN = 2965351
FREQUENCIES = [pow(2, i, P) for i in range(26)]
INPUTS = {
    "norms": "20978ca15ed265162ffdd06373ff48dd3d7075c7b8a31854ead4d7ae3f0b26e0",
    "profiles": "6bc6468e98297acffb687197283d5a452555567e20e0f6b4f5e8d40a483090cb",
    "factors53": "8c9540925ad558d73548943b5cfcaa41faee1d029802452155a597afdc2c3b8e",
}


@lru_cache(maxsize=52)
def degree(a):
    return next(d for d in (1, 2, 4, 13, 26, 52) if pow(a, d, P) == 1)


def prefilter(n, factors, counts):
    forced = 1
    for q, e in factors.items():
        if q == P:
            raise ArithmeticError("ramified factor in a unit norm")
        f = degree(q % P)
        h = f if f % 2 else f//2
        if e % h:
            raise ArithmeticError("norm residue degree failed")
        if q % 3 == 2 and h % 2 == 1:
            if e % f or f == 13:
                counts["forced valuation"] += 1
                return None
            forced *= q**e
    if n < forced*BASE_RATIO:
        counts["initial upper bound"] += 1
        return None
    split = {q: e for q, e in factors.items()
             if q % P == 1 and (q % 3 == 2 or q*forced*BASE_RATIO <= n)}
    if not split:
        counts["no eligible split prime"] += 1
        return None
    if prod(q**e for q, e in split.items()) < BASE_DEN:
        counts["initial lower bound"] += 1
        return None
    if ELL in split:
        raise ArithmeticError("choose a different auxiliary field")
    return forced, split


def retained(directory, counts):
    # Pin all three ordered streams. In particular, reordering profiles
    # independently of the CRT norm file would invalidate the local tests.
    for name, expected in INPUTS.items():
        with (directory/name).open("rb") as src:
            if sha256(src.read()).hexdigest() != expected:
                raise ValueError(f"wrong digest for {name}")
    with ((directory/"norms").open() as src, (directory/"factors53").open() as fs,
          (directory/"profiles").open() as ps):
        for index, (n, line, row) in enumerate(zip(read_norms(src), fs, ps, strict=True), 1):
            factors = list(map(int, line.split()))
            if (prod(factors) != n or factors != sorted(factors)
                    or not all(map(certified, factors))):
                raise ValueError(f"bad factorization on line {index}")
            result = prefilter(n, Counter(factors), counts)
            if result is not None:
                forced, split = result
                yield index, n, forced, split, row


@lru_cache(maxsize=4096)
def weights(q, e):
    # Teichmueller lifting preserves the choice of the root modulo q.
    z = root(q)
    modulus = q**e
    if e > 1:
        z = pow(z, q**(e-1), modulus)
        if z % q != root(q) or pow(z, P, modulus) != 1:
            raise ArithmeticError("failed to lift a root")
    powers = [pow(z, j, modulus) for j in range(P)]
    coeff = [powers[i]+powers[-i] for i in FREQUENCIES]
    # 2 has order 52 and 2^26 = -1, so evaluation is cyclic on 26 entries.
    return coeff+coeff


def places(q, e, profile):
    w = weights(q, e)
    found = []
    for i, j in enumerate(FREQUENCIES):
        value = 18-sum(map(int.__mul__, profile, w[i:i+26]))
        if value % q:
            continue
        power = 1
        while power < e and value % (q**(power+1)) == 0:
            power += 1
        found.append((q, min(j, P-j), power))
        if sum(t for _, _, t in found) == e:
            break
    if sum(t for _, _, t in found) != e:
        raise ArithmeticError(f"inconsistent local valuations at {q}")
    return found


def candidates(n, forced, split, row):
    if n < forced*RATIO:
        return
    profile = list(map(int, row.split()))
    if len(profile) != 26 or sum(profile) != 0:
        raise ValueError("invalid autocorrelation profile")
    active = [place for q, e in split.items() for place in places(q, e, profile)]
    choices = [range(-e, e+1, 2 if q % 3 == 2 else 1) for q, j, e in active]
    for values in product(*choices):
        terms = [(q, j, t) for (q, j, e), t in zip(active, values) if t]
        # Inverting every index simply reflects the putative word.
        if not terms or terms[0][2] < 0:
            continue
        denom = prod(q**abs(t) for q, j, t in terms)
        extra = prod(q**abs(t) for q, j, t in terms if q % 3 != 2)
        if denom >= DEN and n >= forced*extra*RATIO:
            yield terms


def write_primes(directory, dest):
    counts = Counter()
    primes = set()
    for _, _, _, split, _ in retained(directory, counts):
        counts["potential"] += 1
        primes.update(split)
    print(dict(counts), len(primes), "primes")
    if sum(counts.values()) != 845114 or len(primes) != 213248:
        raise ArithmeticError("unexpected prefilter counts")
    with dest.open("x") as out:
        for q in sorted(primes):
            print(q, file=out)


def read_vectors(source):
    values = {}
    with source.open() as src:
        for line in src:
            q, *v = map(int, line.split())
            if q in values:
                raise ValueError("duplicate certificate")
            values[q] = coefficient(q, v)
            if len(values) % 50000 == 0:
                print(len(values), "generators checked", flush=True)
    digest = sha256()
    for q in sorted(values):
        digest.update(f"{q} {values[q]}\n".encode("ascii"))
    print(len(values), "verified vectors, coefficient SHA256", digest.hexdigest(), flush=True)
    return values


def screen(directory, values, dest):
    counts = Counter()
    required = set()
    patterns = considered = 0
    with StringIO() as out:
        for index, n, forced, split, row in retained(directory, counts):
            required.update(split)
            options = list(candidates(n, forced, split, row))
            if not options:
                counts["refined height and local valuations"] += 1
                continue
            considered += len(options)
            if any(q not in values for terms in options for q, j, t in terms):
                counts["missing certificate"] += 1
                continue
            possible = [terms for terms in options
                        if sum(t*CHI[j]*values[q] for q, j, t in terms) % MOD == 0]
            if not possible:
                counts["character obstruction"] += 1
                continue
            counts["survives"] += 1
            patterns += len(possible)
            print(json.dumps([index, list(map(int, row.split())), possible]), file=out)
        data = out.getvalue().encode("ascii")
    if sum(counts.values()) != 845114 or len(required) != 213248:
        raise ArithmeticError("incomplete verification")
    print(dict(counts), considered, "tested,", patterns, "surviving phase patterns")
    if required != set(values) or counts["missing certificate"]:
        raise ArithmeticError("incomplete prime coverage, unresolved rows remain")
    if (considered != 540398 or counts["survives"]+counts["character obstruction"] != 209047):
        raise ArithmeticError("changed pattern coverage")
    if sha256(data).hexdigest() != "0945e7d8c4427404baaff3c4a595adf2a54f1f6b021c0120f1bc529f77dda77e":
        raise ArithmeticError("changed survivor list")
    print("survivors SHA256", sha256(data).hexdigest())
    with dest.open("xb") as stream:
        stream.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--primes", type=Path)
    action.add_argument("--vectors", type=Path)
    parser.add_argument("--survivors", type=Path)
    args = parser.parse_args()
    controls()
    if args.primes:
        write_primes(args.directory, args.primes)
    else:
        if not args.survivors:
            parser.error("--vectors requires --survivors")
        screen(args.directory, read_vectors(args.vectors), args.survivors)


if __name__ == "__main__":
    main()
