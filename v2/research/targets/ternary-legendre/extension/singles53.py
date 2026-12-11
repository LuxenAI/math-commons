"""Check every single-prime phase denominator above the sharp 53 minimum
through 107 times that minimum. A separate character handles the one
exceptional auxiliary prime. See real-pair.md for the word tests.
"""
from argparse import ArgumentParser
from hashlib import sha256
from math import isqrt
from pathlib import Path

from jacobi53 import CHI, ELL, MOD, P, certified, coefficient, controls, evaluate, root

LOW = 2965351
HIGH = LOW*107
SPECIAL = [-718, -410, -326, 358, -1542, 1130, -870, 970, 698, -936, -1948,
           -342, -449, -694, -162, 386, -772, -686, -514, 22, 1226, -614, 720,
           112, 418, 506, 330, 42, 528, -158, 14, 812, 382, -942, 42, 1194,
           644, 120, -810, 1206, -490, -1046, 206, -1508, 78, 1086, 838,
           1107, 34, -172, -104, 722, 282]


def special():
    # The usual auxiliary field cannot test itself. Apply the same lemma
    # over a new prime. Only nonvanishing is used, with no rescaling.
    v, q = SPECIAL, ELL
    ell, z, base = 321305081, 321132859, 111988234
    if (not certified(ell) or (ell-1) % (P*MOD) or pow(z, P, ell) != 1 or z == 1
            or pow(base, MOD, ell) != 1 or base == 1):
        raise ArithmeticError("invalid second auxiliary field")
    r = root(q)
    corr = [sum(a*b for a, b in zip(v, v[j:]+v[:j])) for j in range(27)]
    if (len(v) != P or sum(v) or corr[0] != 2*q or sorted(corr[1:]) != [-q]+[0]*25
            or any(evaluate(v, pow(r, j, q), q) for j in range(1, 27))):
        raise ArithmeticError("invalid exceptional vector")
    logs = {pow(base, i, ell): i for i in range(MOD)}
    value = sum(CHI[j]*logs[pow(evaluate(v, pow(z, j, ell), ell), (ell-1)//MOD, ell)]
                for j in range(1, P)) % MOD
    if value != 2830:
        raise ArithmeticError("exceptional prime failed")
    print("auxiliary exception", q, value, flush=True)


def required():
    # Sieve all q = 106 i + 1. Multiples of 2 or 53 are impossible.
    step = 2*P
    alive = bytearray([1])*((HIGH-1)//step+1)
    alive[0] = 0
    for p in range(3, isqrt(HIGH)+1, 2):
        if p % P == 0:
            continue
        i = -pow(step, -1, p) % p
        if step*i+1 == p:
            i += p
        alive[i::p] = bytes((len(alive)-1-i)//p+1)
    primes = {step*i+1 for i, ok in enumerate(alive) if ok and step*i+1 > LOW}
    if len(primes) != 325294 or ELL not in primes:
        raise ArithmeticError("incorrect split-prime coverage")
    primes.remove(ELL)
    return primes


def checked(required, paths):
    values = {}
    for path in paths:
        with path.open() as src:
            for line in src:
                first, tail = line.split(maxsplit=1)
                q = int(first)
                if q not in required:
                    continue
                c = coefficient(q, list(map(int, tail.split())))
                if values.setdefault(q, c) != c:
                    raise ArithmeticError(f"conflict at {q}")
        print(len(values), "coefficients checked", flush=True)
    return values


def verify(primes, values):
    if primes != set(values):
        raise ArithmeticError(f"missing {len(primes-set(values))} generators")
    digest = sha256()
    candidates = []
    for q in sorted(values):
        digest.update(f"{q} {values[q]}\n".encode("ascii"))
        if not values[q]:
            candidates.append([(q, 1)])
    if digest.hexdigest() != "64e28064b599ee1eb8c83e918c1c20f2027fb1307d7dab32e155d04be0edd744" or len(candidates) != 56:
        raise ArithmeticError("changed split-prime coverage")
    print("coefficients SHA256", digest.hexdigest(), flush=True)
    print(len(candidates), "prime candidates", candidates, flush=True)
    from real_pair import screen
    stats = screen(candidates)
    print(dict(stats))
    if stats != {"supports": 56, "partitions": 16719, "spectral survivors": 10,
                 "inert": 4, "mate patterns": 3, "character": 3, "nonpositive": 1,
                 "general valuations": 1, "symmetric only": 1, "general patterns": 0,
                 "general phases": 0}:
        raise ArithmeticError("changed mate screen")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--primes", type=Path)
    p.add_argument("--vectors", type=Path, nargs="+", default=[])
    args = p.parse_args()
    controls()
    special()
    need = required()
    values = checked(need, args.vectors)
    if args.primes:
        with args.primes.open("x") as out:
            for q in sorted(need-set(values)):
                print(q, file=out)
        print(len(need-set(values)), "new vectors required")
    else:
        verify(need, values)
