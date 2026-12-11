"""Exact remaining split check for H=35 in k-ratio.md, using integers only."""

from argparse import ArgumentParser
from bisect import bisect_right
from math import gcd, isqrt

LIMIT = 35_000_000_000
PRODUCT = (8*LIMIT + 1)//35
MAX_POWER = 17*isqrt(LIMIT)


def power_buckets():
    """Sort prime powers coprime to 2,3,5,7,17 into residue buckets."""
    marked = bytearray(MAX_POWER + 1)
    for q in range(2, isqrt(MAX_POWER) + 1):
        if not marked[q]:
            marked[q*q::q] = bytes([1]) * (1 + (MAX_POWER - q*q)//q)
    buckets = [[] for _ in range(192)]
    for q in range(11, MAX_POWER + 1):
        if marked[q] or q == 17:
            continue
        n = q
        while n <= MAX_POWER:
            buckets[n % 192].append(n)
            n *= q
    for bucket in buckets:
        bucket.sort()
    return buckets


def projection_factors(F, G, L, k):
    """Gcds covering any row prime power with exceptional split (F,G)."""
    f, g = F*F, G*G
    x = ((L//3)*pow(f, -1, g)) % g
    if x == 0:
        x = g
    while 3*f*x < L:
        value = gcd(k, 3*x-g)
        if value > 1:
            yield value
        x += g


def check(unpruned=False):
    buckets = power_buckets()
    small = sorted(u for bucket in buckets for u in bucket if u*u <= PRODUCT)
    total = partial = 0
    survivors = []
    for U in small:
        upper = PRODUCT//U
        if not unpruned:
            upper = min(upper, 1265*U)
            if U > 1226:
                upper = min(upper, (1226*35*U)//(U-1226))
        for e in (1, -1):
            # k == -e mod 24 and 35UV = 8k + e.
            residue = -7*e*pow(35*U, -1, 192) % 192
            bucket = buckets[residue]
            for j in range(bisect_right(bucket, U),
                           bisect_right(bucket, upper)):
                V = bucket[j]
                if gcd(U, V) != 1:
                    continue
                d = 35*U*V
                k = (d-e)//8
                if k <= 10**8 or k % 17 == 0:
                    continue
                total += 1
                L = 34*k*d+2
                for A, B in ((1, 35), (5, 7)):
                    left = list(projection_factors(A*U, B*V, L, k))
                    if not left:
                        continue
                    partial += 1
                    right = list(projection_factors(B*U, A*V, L, k))
                    if any(a*b % k == 0 for a in left for b in right):
                        survivors.append((U, V, e, A, k))
    return total, partial, survivors


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--unpruned", action="store_true", help="omit two extra size bounds")
    args = parser.parse_args()
    total, partial, survivors = check(args.unpruned)
    print(total, partial, len(survivors))
    expected = (8658820, 699059) if args.unpruned else (706138, 56718)
    if (total, partial) != expected:
        raise ValueError(f"coverage mismatch: expected {expected}")
    if survivors:
        raise ValueError(f"survivors include {survivors[:20]}")
