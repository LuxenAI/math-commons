"""Construct and check half-system generators for the length-53 ideal test.

Only generation uses short53. The verifier needs no lattice reduction, and
accepts any vector meeting the explicit integer and finite-field identities.
"""
import argparse
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

from math import isqrt


def certified(q):
    # The entire sharp height certificate is checkable with the standard library.
    if q <= 16000000:
        return q > 1 and all(q % d for d in range(2, isqrt(q)+1))
    from factor53 import certified as flint_prime
    return flint_prime(q)

P = 53
MOD = 4889
ELL = 15028787
W = 1972
Z = 1394016
A = 12606439
CHI = {pow(2, i, P): pow(W, i, MOD) for i in range(P-1)}
LOG = {pow(A, i, ELL): i for i in range(MOD)}
FUNCTIONAL = [(pow(Z, j, ELL), weight) for j, weight in CHI.items()]


@lru_cache(maxsize=8192)
def root(q):
    if q % P != 1 or not certified(q):
        raise ValueError("expected a split prime")
    for b in range(2, q):
        r = pow(b, (q-1)//P, q)
        if r != 1:
            if pow(r, P, q) != 1:
                raise ArithmeticError("wrong root order")
            return r
    raise ArithmeticError("missing 53rd root")


def evaluate(v, z, q):
    x = 0
    for a in reversed(v):
        x = (x*z+a) % q
    return x


def functional(v):
    return sum(weight*LOG[pow(evaluate(v, z, ELL), (ELL-1)//MOD, ELL)]
               for z, weight in FUNCTIONAL) % MOD


def coefficient(q, v):
    """Verify a solver's vector and compute its class coefficient."""
    z = root(q)
    if q == ELL or len(v) != P or sum(v) != 0 or sum(x*x for x in v) != 2*q:
        raise ValueError(f"invalid vector for {q}")
    # The other 26 cyclic correlations are the same by reversal.
    corr = [sum(a*b for a, b in zip(v, v[j:]+v[:j])) for j in range(1, 27)]
    if sorted(corr) != [-q] + [0]*25:
        raise ValueError(f"wrong autocorrelations at {q}")
    if any(evaluate(v, pow(z, j, q), q) for j in range(1, 27)):
        raise ValueError(f"wrong ideal above {q}")
    return functional(v)


def direct(q):
    """Small independent control. Each count is a Jacobi sum coefficient."""
    z = root(q)
    index = {pow(z, j, q): j for j in range(P)}
    counts = [0]*P
    for x in range(2, q):
        counts[index[pow(x*(1-x) % q, (q-1)//P, q)]] += 1
    return [counts[i]-counts[i-1] for i in range(P)]


def controls():
    if (not all(map(certified, (P, MOD, ELL))) or (ELL-1) % (P*MOD)
            or pow(Z, P, ELL) != 1 or Z == 1
            or pow(A, MOD, ELL) != 1 or len(LOG) != MOD
            or len(CHI) != 52 or len(set(CHI.values())) != 52
            or pow(W, 52, MOD) != 1 or CHI[52] != MOD-1
            or sum(CHI[j] for j in range(1, 27)) % MOD):
        raise ArithmeticError("bad auxiliary parameters")
    for q, expected in [(107, 1748), (743, 2748)]:
        v = direct(q)
        if coefficient(q, v) != expected:
            raise ArithmeticError("direct Jacobi control failed")
        for j in range(1, P):
            permuted = [v[i*pow(j, -1, P) % P] for i in range(P)]
            if functional(permuted)*CHI[j] % MOD != expected:
                raise ArithmeticError("wrong functional orientation")
    try:
        coefficient(107, [0]*P)
    except ValueError:
        pass
    else:
        raise ArithmeticError("accepted zero vector")


def generate(q):
    from short53 import short
    v = short(q, root(q))
    if v is None:
        return None
    v = list(map(int, v))
    c = coefficient(q, v)
    if q < 10000 and coefficient(q, direct(q)) != c:
        raise ArithmeticError("Jacobi sum and lattice calculation disagree")
    return " ".join(map(str, (q, *v)))+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("primes", type=Path)
    parser.add_argument("vectors", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    controls()
    with args.primes.open() as src:
        primes = list(map(int, src))
    if sorted(set(primes)) != primes or ELL in primes:
        raise ValueError("expected distinct ordered primes avoiding the auxiliary prime")
    missing = 0
    with args.vectors.open("x") as out, Pool(args.jobs) as pool:
        for i, line in enumerate(pool.imap(generate, primes, chunksize=8), 1):
            if line is None:
                missing += 1
                print("no certificate for", primes[i-1], flush=True)
            else:
                out.write(line)
            if i % 1000 == 0 or i == len(primes):
                out.flush()
                print(i, "processed,", missing, "without a certificate", flush=True)


if __name__ == "__main__":
    main()
