"""Independent replay of projection.md, using Python 3.8+ and the standard library.

Run python3 -IB projection_check.py --limit 10000000. The signed progression
u = -1 mod 24 covers 1 < |u| <= limit. Sieve the two linear forms in bounded
segments, solve for y downwards, keep both orientations at every S, and test
the first ordinary row by exact rational moments. Test powers of two directly
in the residue group modulo 3S. No imports from the primary replay.

The default run checks the six rejection counts and all 16 late parameters.
Larger bounds, including 100000000, use the same segment size. Passing these
necessary conditions does not certify the existence of any words.
"""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
from math import isqrt, prod


def factor_segment(values, a, b):
    """Full prime powers of |a*u+b| for a progression of step 24."""
    rest = [abs(a*u+b) for u in values]
    factors = [[] for _ in values]
    # Neither form has a factor 2 or 3. Each other trial divisor divides
    # one progression class. Composite divisors find no remaining multiples
    # because smaller primes have already been removed with full multiplicity.
    for q in range(5, isqrt(max(rest)) + 1, 2):
        if q % 3 == 0:
            continue
        start = -(a*values.start+b) * pow(24*a, -1, q) % q
        for i in range(start, len(values), q):
            if rest[i] % q:
                continue
            power = 1
            while rest[i] % q == 0:
                rest[i] //= q
                power *= q
            factors[i].append(power)
    for i, remaining in enumerate(rest):
        if remaining > 1:
            factors[i].append(remaining)
    return factors


def column_options(parts, energy, lengths):
    """List actual (D1,D2,x,y) choices, including their simultaneous swaps."""
    divisors = [1]
    for power in parts:
        divisors += [u*power for u in divisors]
    d = prod(parts)
    choices = {s: [] for s in lengths}
    target = energy // 3
    for u in divisors:
        v = d // u
        if u == 1 or u >= v:
            continue
        # Begin with the largest y in its class for which x is positive.
        residue = target * pow(v*v, -1, u*u) % (u*u)
        maximum = (target - 1) // (v*v)
        y = maximum - (maximum - residue) % (u*u)
        while y > 0:
            x = (target - v*v*y) // (u*u)
            for s in lengths:
                if (3*x-v*v) % s or (3*y-u*u) % s:
                    continue
                if min(v*v + 3*(s-1)*x, u*u + 3*(s-1)*y) < s*s:
                    continue
                choices[s].extend(((u, v, x, y), (v, u, y, x)))
            y -= u*u
    return choices


def row_moment(n, u, v, energy):
    B = energy // 48
    c = B * pow(u*u, -1, v*v) % (v*v) if v > 1 else 0
    a = Fraction(-c, v*v)
    b = a + Fraction(B, (u*v)**2)
    N = n - 1
    first = (4*v*v - 3*c) * pow(3*v*v, -1, n) % n
    # -1 < a <= b < 6, so -6N < M < N. In M = first + n*t the
    # quotient must therefore be between -6 and 0 inclusive.
    for t in range(-6, 1):
        M = first + n*t
        mean = Fraction(-M, N)
        if not a <= mean <= b:
            continue
        z = M % N
        if Fraction(z*(N-z), N) <= Fraction(N, n)*(b-mean)*(mean-a):
            return True
    return False


def valuation_ok(s, x, y):
    while x % 4 == 0:
        x //= 4
    while y % 4 == 0:
        y //= 4
    if x % 2 and y % 2:
        return True
    # A hit on -1 automatically has odd exponent because of the factor 3.
    modulus = 3*s
    power = 2
    while power not in (1, modulus-1):
        power = 2*power % modulus
    return power == 1


def classify(t, ss, rr):
    k, d = abs(t), abs(8*t+1)
    if k*d % 17 == 0:
        return "not coprime"
    if len(ss) == 1:
        return "one prime in k"
    if len(rr) == 1:
        return "one prime in d"
    energy = 34*k*d + 2
    choices = column_options(rr, energy, ss)
    if not all(choices.values()):
        return "gamma"
    passed_energy = passed_moment = False
    for assignment in product(*(choices[s] for s in ss)):
        folds = []
        for r in rr:
            # Absence of gamma_2 on SR is equivalent to absence of alpha_1.
            u = prod(s for s, (_, v, _, _) in zip(ss, assignment) if v % r == 0)
            v = k // u
            if 16*r*r*(u*u+v*v) > 128*k*k + (r-1)*energy:
                break
            folds.append((r, u, v))
        else:
            passed_energy = True
            if not all(row_moment(r, u, v, energy) for r, u, v in folds):
                continue
            passed_moment = True
            if all(valuation_ok(s, x, y) for s, (_, _, x, y) in zip(ss, assignment)):
                return "survives"
    if passed_moment:
        return "parity"
    return "alpha moment" if passed_energy else "alpha energy"


def scan(limit, batch=65536):
    if limit < 1 or batch < 1:
        raise ValueError("positive limit and batch size required")
    first = -1 - 24*((limit-1)//24)
    counts, late = Counter(), []
    for start in range(first, limit+1, 24*batch):
        values = range(start, min(start + 24*batch, limit+1), 24)
        # Keep u = -1 in the progression until after both sieves.
        ss = factor_segment(values, 1, 0)
        rr = factor_segment(values, 8, 1)
        for t, ks, ds in zip(values, ss, rr):
            if t == -1:
                continue
            stage = classify(t, ks, ds)
            counts[stage] += 1
            if stage in ("alpha moment", "parity", "survives"):
                late.append((t, stage))
    if sum(counts.values()) != (limit+1)//24 + (limit-1)//24:
        raise ValueError("signed progression coverage failed")
    return counts, late


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=10_000_000)
    limit = parser.parse_args().limit
    counts, late = scan(limit)
    if limit == 10_000_000:
        expected = Counter({"not coprime": 98039, "one prime in k": 156124,
                            "one prime in d": 110989, "gamma": 468164,
                            "alpha moment": 15, "parity": 1})
        last = [-7364617, -5576497, -4269265, -4166617, -2391865, -1613473,
                -1195537, -555817, 47135, 103943, 240143, 578423,
                2420543, 4797863, 8851583, 9153503]
        if counts != expected or late != [
                (t, "parity" if t == -1613473 else "alpha moment") for t in last]:
            raise ValueError("changed rejection counts or late parameters")
    if limit == 100_000_000:
        import json
        from pathlib import Path
        receipt = json.loads(Path(__file__).with_name("projection-receipt.json").read_text())
        if receipt != {"limit": 100_000_000, "parameter_count": sum(counts.values()),
                       "first_rejection": dict(counts),
                       "last_cases": [list(item) for item in sorted(late)]} or counts["survives"]:
            raise ValueError("projection replay differs from the large checked run")
    print(f"{sum(counts.values())} signed parameters with 1 < |u| <= {limit}")
    print(dict(counts))
    print("Late parameters:", late)
    if counts["survives"]:
        raise SystemExit("Unresolved parameters survived the projection tests.")


if __name__ == "__main__":
    main()
