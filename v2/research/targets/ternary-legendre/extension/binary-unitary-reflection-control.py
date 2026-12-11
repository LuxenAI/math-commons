"""Check the reflection and unitary identities in the binary cyclic ring at 11."""
from collections import Counter
from itertools import combinations


def mask(sites):
    return sum(1 << j for j in sites)


def rotate(a, shift, p):
    return ((a << shift) & ((1 << p) - 1)) | (a >> (p-shift))


def reverse(a, p):
    return mask((-i) % p for i in range(p) if a >> i & 1)


def product(a, b, p):
    result = 0
    for i in range(p):
        if a >> i & 1:
            result ^= rotate(b, i, p)
    return result


def check(p):
    units = [u for u in range(1 << p) if product(u, reverse(u, p), p) == 1]
    reflected = {}
    for m in range(1, p):
        for sites in combinations(range(p), m):
            a = mask(sites)
            # A reflection about c sends j to 2c-j.
            centers = [c for c in range(p) if rotate(reverse(a,p), 2*c % p, p) == a]
            if centers:
                if len(centers) != 1:
                    raise ValueError("two centers in a nonconstant set")
                reflected[a] = centers[0]
    same = Counter()
    for a, ca in reflected.items():
        for u in units:
            b = product(u, a, p)
            if b not in reflected:
                continue
            cb = reflected[b]
            if rotate(a, -ca % p, p) != rotate(b, -cb % p, p):
                raise ValueError("centered reflected masks differ")
            t = 2*(ca-cb) % p
            ur = reverse(u, p)
            if ur != rotate(u,t,p) or product(u,u,p) != 1 << (-t % p):
                raise ValueError("failed cyclic identity")
            if u.bit_count() != 1:
                raise ValueError("nonmonomial co-reflection")
            same[a.bit_count() % 2] += 1
    if (len(units), len(reflected), same[0], same[1]) != (33, 682, 3751, 3751):
        raise ValueError(f"unexpected totals: {len(units)}, {len(reflected)}, {same}")
    print(len(units), "binary unitary operators;", len(reflected), "reflected nonconstant masks;")
    print(same[0], "even-size and", same[1], "odd-size reflected images, all from monomials")


if __name__ == "__main__":
    check(11)
