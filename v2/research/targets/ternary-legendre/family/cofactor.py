"""Exclude small cofactors at seventeen columns without an upper cutoff on k.

The input S is a full prime power. The other full prime power T is unbounded.
The default checks every eligible S through 31. See cofactor.md.
"""
import argparse
from collections import defaultdict
from itertools import product
from math import gcd, isqrt, prod

EXPECTED = {
    5: (2616, 1157), 7: (5008, 2136), 11: (20052, 8608),
    13: (16903, 7134), 19: (46347, 19462), 23: (60448, 25082),
    25: (56065, 24791), 29: (87196, 36317), 31: (98581, 40913),
}


def primes(limit):
    keep = bytearray(b"\1") * (limit + 1)
    for p in range(2, limit+1):
        if keep[p]:
            yield p
            for j in range(p*p, limit+1, p):
                keep[j] = 0


def allowed(r, s, c):
    """Test the first ordinary row, enlarging its interval to width 5667/1000."""
    n = r-1
    den = 1000*s*s
    lo = -1000*c
    hi = lo + 5667*s*s
    residue = (4*s*s-3*c)*pow(3*s*s, -1, r) % r
    for m in range(residue-6*r, residue+1, r):
        if not n*lo <= -m*den <= n*hi:
            continue
        z = m % n
        if r*z*(n-z)*den**2 <= (n*hi+m*den)*(-m*den-n*lo):
            return True
    return False


def products(groups):
    return map(prod, product(*groups))


def candidates(s):
    """Join disjoint prime-power lists by the required residue of d."""
    modulus = 192*s**3
    targets = defaultdict(set)
    for w in range(-pow(s, -1, 24) % 24, 24*s*s, 24):
        if gcd(w, s) == 1:
            c = (17*s*w+1)*pow(24*w*w, -1, s*s) % (s*s)
            for e in (1, -1):
                targets[c].add((e*(8*s*w+1) % modulus, e))
    powers = []
    for p in primes(17*s*s):
        if p in (2, 3, 17) or s % p == 0:
            continue
        q, group = p, []
        while q <= 17*s*s:
            group.append(q)
            q *= p
        powers.append(group)
    for c, residues in targets.items():
        groups = []
        for group in powers:
            options = [q for q in group if q < 17 or allowed(q, s, c)]
            if options:
                groups.append((1, *options))
        # Balance the number of products on the two sides of the join.
        halves = [[], []]
        sizes = [1, 1]
        for group in sorted(groups, key=len, reverse=True):
            side = int(sizes[0] > sizes[1])
            halves[side].append(group)
            sizes[side] *= len(group)
        index = defaultdict(list)
        for a in products(halves[0]):
            index[a % modulus].append(a)
        for b in products(halves[1]):
            inverse = pow(b, -1, modulus)
            for residue, e in residues:
                for a in index.get(residue*inverse % modulus, ()):
                    d = a*b
                    t, rem = divmod(d-e, 8*s)
                    if rem:
                        raise ValueError("bad product congruence")
                    if t > s and s*t > 10_000_000 and t % 17 and gcd(t, s) == 1:
                        yield e, t, d


def square_masks(s):
    """For each small prime, store bitsets of possible discriminant indices."""
    lower, count = 1-300*s*s, 200*s*s+1
    tests = []
    for q in primes(110):
        if q < 5:
            continue
        squares = {i*i % q for i in range(q)}
        block = sum(1 << j for j in range(q) if -4*(lower+3*j) % q in squares)
        # Replicate a q-bit pattern without overlapping the copies.
        copies = ((1 << (q*((count+q-1)//q)))-1) // ((1 << q)-1)
        patterns = []
        for shift in range(q):
            rotated = ((block << shift) | (block >> (q-shift))) % (1 << q)
            patterns.append(rotated*copies)
            for j in range(q):
                expected = (12*shift-4*(lower+3*j)) % q in squares
                if bool(rotated >> j & 1) != expected:
                    raise ValueError("incorrect quadratic residue mask")
        tests.append((q, patterns, pow(12, -1, q)))
    return lower, (1 << count)-1, tests


def square_possible(s, d, e, table):
    lower, bits, tests = table
    total = 18*s*d-16*e*s
    for prime, patterns, inverse in tests:
        if d % prime == 0:
            continue
        shift = (total*pow(d, -1, prime))**2 * inverse % prime
        bits &= patterns[shift]
        if not bits:
            return False
    while bits:
        bit = bits & -bits
        bits -= bit
        w = lower + 3*(bit.bit_length()-1)
        rad = total*total-4*w*d*d
        if rad >= 0 and isqrt(rad)**2 == rad:
            return True
    return False


SMALL = list(primes(1000))


def possible_prime_power(t):
    for p in SMALL:
        if t % p == 0:
            while t % p == 0:
                t //= p
            return t == 1
    return True  # Retain every unclassified integer.


def verify(s):
    table = square_masks(s)
    before = after = 0
    for e, t, d in candidates(s):
        before += 1
        if not possible_prime_power(t):
            continue
        after += 1
        if square_possible(s, d, e, table):
            raise ValueError(f"unresolved split S={s}, T={t}, d={d}")
    if (before, after) != EXPECTED[s]:
        raise ValueError(f"coverage changed for S={s}: {before}, {after}")
    print(f"S={s}, products={before}, after trial division={after}, squares=0", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("factors", nargs="*", type=int, help="subset of the nine full powers")
    for s in parser.parse_args().factors or EXPECTED:
        verify(s)
