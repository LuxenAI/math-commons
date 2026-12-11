"""Verify affine matches of 17- and 18-site color masks by cyclic field arithmetic."""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

P = 53
PHI = (1 << P) - 1  # Phi_53 = 1 + Z + ... + Z^52, also the full cyclic mask.
DEGREE = P - 1
ORDER = (1 << DEGREE) - 1
PRIMES = (3, 5, 53, 157, 1613, 2731, 8191)
GENERATOR = 19  # Z^4 + Z + 1 in F2[Z]/Phi_53.
CENSUS_SHA256 = "697c818f938409d63689ca31cd379f3c764dab5f61a67ea9b586e6cfa830dce5"
MATCH_SHA256 = "07f632ee3dfa6672bceb092c5abbe42bdfb3d00a57b9a21a919b4286850dcda6"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def multiply(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        if a >> DEGREE:
            a ^= PHI
        b >>= 1
    return result


def power(a, n):
    result = 1
    while n:
        if n & 1:
            result = multiply(result, a)
        a = multiply(a, a)
        n >>= 1
    return result


def logarithm(u):
    # The group order is squarefree. Recover the discrete logarithm modulo
    # each prime from a cycle of length at most 8191, then recombine by CRT.
    result = 0
    for prime in PRIMES:
        factor = ORDER // prime
        step, target = power(GENERATOR, factor), power(u, factor)
        value = 1
        for exponent in range(prime):
            if value == target:
                break
            value = multiply(value, step)
        else:
            raise ValueError("missing prime-order discrete logarithm")
        result += factor * pow(factor, -1, prime) * exponent
    result %= ORDER
    require(power(GENERATOR, result) == u, "discrete logarithm")
    return result


def sites(mask):
    return (i for i in range(P) if mask & (1 << i))


def image(mask, slope):
    return sum(1 << (j * slope % P) for j in sites(mask))


def convolve(a, b):
    result = 0
    for i in sites(a):
        result ^= ((b << i) & PHI) | (b >> (P - i))
    return result


def solutions(e, log_u):
    """Primitive components of all solutions of x^(2^e) = ux, including zero."""
    degree = math.gcd(e, DEGREE)
    divisor = (1 << degree) - 1
    if log_u % divisor:
        return [0]
    cofactor = ORDER // divisor
    exponent = ((1 << e) - 1) // divisor
    log_x = (log_u // divisor) * pow(exponent, -1, cofactor) % cofactor
    basis_value = power(GENERATOR, log_x)
    # All solutions form x * F_(2^degree). A primitive element of the
    # subfield supplies its polynomial basis, including 1 at degree one.
    subfield_generator = power(GENERATOR, cofactor)
    space = [0]
    for _ in range(degree):
        space += [a ^ basis_value for a in space]
        basis_value = multiply(basis_value, subfield_generator)
    require(len(set(space)) == 1 << degree, "subfield basis")
    return space


def controls():
    require(math.prod(PRIMES) == ORDER and
            all(all(q % k for k in range(2, math.isqrt(q) + 1)) for q in PRIMES),
            "field group factorization")
    require(len({pow(2, e, P) for e in range(DEGREE)}) == DEGREE, "irreducibility")
    require(power(GENERATOR, ORDER) == 1 and
            all(power(GENERATOR, ORDER // q) != 1 for q in PRIMES), "field generator")

    # Plant solutions of both target weights, with a 16-element solution
    # space in the primitive component. Choose the unit of odd augmentation
    # that sends the chosen interval to its dilation by 16.
    for weight in (17, 18):
        a = (1 << weight) - 1
        u = power(a, 15)
        require(a in solutions(4, logarithm(u)), "planted primitive component")
        odd_lift = u if u.bit_count() % 2 else u ^ PHI
        require(convolve(odd_lift, a) == image(a, 16), "planted cyclic equality")


def census_units():
    data = Path(__file__).with_name("binary-unitary-53-13.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == CENSUS_SHA256, "census receipt hash")
    units = []
    for chunk in json.loads(data)["cuts"].values():
        for line in chunk.splitlines():
            if line.startswith("unit "):
                tag, prime, weight, mask, labels = line.split()
                require((tag, prime, weight, labels) == ("unit", "53", "13", "0" * 13),
                        "binary representative")
                units.append(int(mask))
    require(len(set(units)) == len(units) == 7, "seven census representatives")
    return units


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write sorted lines U slope A B")
    args = parser.parse_args()
    controls()
    hits = []
    dimensions = Counter()
    counts = Counter()
    for unit in census_units():
        primitive_unit = unit ^ PHI if unit >> DEGREE else unit
        log_u = logarithm(primitive_unit)
        for e in range(1, DEGREE):
            slope = pow(2, e, P)
            if slope == P - 1:
                continue
            slope_order = DEGREE // math.gcd(e, DEGREE)
            space = solutions(e, log_u)
            # Each primitive component has exactly two lifts to the full ring.
            # Adding Phi toggles the principal component, on which U acts as 1.
            dimensions[slope_order, len(space).bit_length()] += 1
            for x in space:
                for mask in (x, x ^ PHI):
                    weight = mask.bit_count()
                    if weight in (17, 18):
                        out = image(mask, slope)
                        require(convolve(unit, mask) == out, "failed literal convolution")
                        hits.append((unit, slope, mask, out))
                        counts[slope_order, weight] += 1
    require(dimensions == {(4, 14): 14, (13, 1): 60, (13, 5): 24,
                           (26, 3): 84, (52, 2): 168}, "solution dimensions")
    require(counts == {(4, 17): 1644, (13, 17): 2, (13, 18): 14,
                       (26, 17): 2, (26, 18): 4, (52, 17): 6}, "weight counts")
    data = "".join("%d %d %d %d\n" % row for row in sorted(hits)).encode("ascii")
    require(hashlib.sha256(data).hexdigest() == MATCH_SHA256, "full mask list")
    if args.output:
        args.output.write_bytes(data)
    print(f"{len(hits)} affine color matches; SHA-256 {MATCH_SHA256}")


if __name__ == "__main__":
    main()
