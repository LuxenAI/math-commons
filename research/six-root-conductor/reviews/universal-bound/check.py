"""Exact checks for the exceptional blocks and orbit arithmetic in the review."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from math import gcd, prod


@lru_cache(None)
def cyclotomic(n):
    """Find Phi_n by monic division of X^n - 1, in ascending degree."""
    poly = [-1] + [0] * (n - 1) + [1]
    for d in range(1, n):
        if n % d:
            continue
        divisor = cyclotomic(d)
        quotient = [0] * (len(poly) - len(divisor) + 1)
        for i in reversed(range(len(quotient))):
            quotient[i] = poly[i + len(divisor) - 1]
            for j, coeff in enumerate(divisor):
                poly[i + j] -= quotient[i] * coeff
        assert not any(poly)
        poly = quotient
    return tuple(poly)


class Field:
    def __init__(self, n):
        self.n = n
        self.units = [u for u in range(n) if gcd(n, u) == 1]
        relation = cyclotomic(n)
        self.roots = []
        vector = [1] + [0] * (len(relation) - 2)
        for _ in range(n):
            self.roots.append(tuple(vector))
            shifted = [0] + vector[:-1]
            vector = [a - vector[-1] * c for a, c in zip(shifted, relation)]
        assert tuple(vector) == self.roots[0] and len(set(self.roots)) == n

    def value(self, terms, unit=1, shift=0):
        vectors = [self.roots[(unit * e + shift) % self.n] for e in terms]
        return tuple(map(sum, zip(*vectors)))

    def projective_group(self, terms):
        # All callers use even square-free n, so this lists every possible phase.
        rotations = {self.value(terms, shift=t) for t in range(self.n)}
        return [u for u in self.units if self.value(terms, unit=u) in rotations]

    def conductor_and_index(self, terms):
        fixed = {u for u in self.units if self.value(terms, u) == self.value(terms)}
        for d in range(1, self.n + 1):
            if self.n % d == 0:
                kernel = {u for u in self.units if (u - 1) % d == 0}
                if kernel <= fixed:
                    return d, len(fixed) // len(kernel)


def exceptional(p, ceiling):
    field = Field(6 * p)
    counts = Counter()
    for subset in combinations(range(1, p), (p - 1) // 2):
        for sign in (-1, 1):
            terms = [sign * p] + [6 * j for j in subset]
            group = field.projective_group(terms)
            assert len(group) <= ceiling
            if p == 5:
                assert len({u % 5 for u in group}) == len(group)
            counts[len(group)] += 1
    print(f"p={p}: {sum(counts.values())} halves; projective orders {dict(sorted(counts.items()))}")


def partitions(n, low=1):
    if not n:
        yield ()
    for first in range(low, n + 1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def orbit_tables():
    small = {1: 1, 2: 2, 3: 4, 4: 6, 5: 12}
    for n in (5, 6):
        rows = {}
        for sizes in partitions(n):
            if len(sizes) == 1:
                continue
            types = sorted(Counter(sizes).items())
            bounds = []
            for orbits in product(*(partitions(count) for _, count in types)):
                bound = prod(r * small[s] for (s, _), rs in zip(types, orbits) for r in rs)
                if sizes == (3, 3) and orbits == ((1, 1),):
                    bound = max(4, 4 * 3)
                bounds.append(bound)
            rows[sizes] = max(bounds)
        assert max(rows.values()) == (8 if n == 5 else 12)
        print(f"n={n} multi-coset ceilings: {rows}")


if __name__ == "__main__":
    for prime, ceiling in ((5, 4), (7, 6), (11, 10)):
        exceptional(prime, ceiling)
    orbit_tables()
    field = Field(210)
    residual = (
        ((0, 1, 31, 91, 120, 150), 6),
        ((0, 1, 42, 121, 151, 196), 6),
        ((0, 2, 28, 84, 152, 196), 8),
    )
    for terms, expected_order in residual:
        ratio_order = 210 // gcd(210, *terms)
        order = len({u % ratio_order for u in field.projective_group(terms)})
        print(f"sweep residual {terms}: exact projective order {order}")
        assert order == expected_order
    cases = (
        (60, (25, 27, 39), (60, 2)),
        (140, (5, 7, 45, 63, 125), (140, 12)),
        (140, (0, 5, 7, 45, 63, 125), (140, 12)),
        (420, (175, 189, 21, 60, 120, 240), (420, 12)),
    )
    for n, exponents, expected in cases:
        actual = Field(n).conductor_and_index(exponents)
        print(f"ambient {n}, exponents {exponents}, (conductor, index) = {actual}")
        assert actual == expected
