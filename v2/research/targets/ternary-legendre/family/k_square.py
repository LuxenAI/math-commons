"""Check the square-free (3,3) upper bound in k-square.md, using integers."""

from fractions import Fraction
from itertools import combinations
from math import isqrt, prod

LIMIT = 10**14


def check():
    primes = [x for x in range(5, 140*59) if x != 17
              and all(x % j for j in range(2, isqrt(x)+1))]
    # Lower bounds on the density after deleting the smallest prime.
    for bounds in ((101, 103, 211, 464, 928), (101, 103, 107, 2500, 20000)):
        if 34*prod(x-1 for x in bounds) <= 33*prod(bounds):
            raise ValueError("second-prime estimate failed")

    triples = 0
    maxima = [0]*4
    for q, r in combinations([x for x in primes if x <= 97], 2):
        if q > 59:
            break
        for s in primes:
            if s <= r:
                continue
            if s >= 140*q:
                break
            # Each of the four remaining bases after q,r is at least s.
            if (17*(q-1)*(r-1)*(s-1)**4 >= 16*q*r*s**4
                    or 34*(r-1)*(s-1)**4 >= 33*r*s**4):
                break
            triples += 1
            m = q*r*s
            if m >= 10**8 // 2:
                raise ValueError("fold size not covered")
            lower = max(Fraction(1, 35*q*r),
                        Fraction(1, 35*q) - Fraction(1, s),
                        1 - Fraction(16*m, 17*(q-1)*(r-1)*(s-1)),
                        1 - Fraction(33*r*s, 34*(r-1)*(s-1)))
            t_cap = int(3/lower)
            refined = lower - Fraction(2*s*t_cap, LIMIT)
            if refined > 0:
                t_cap = min(t_cap, int(1/refined))
            u_cap = 70*m
            # If u,v belong to the same side the other side is <= r*s*t.
            cap = r*s*t_cap
            factors = (q, r, s, t_cap)
            for pair in combinations(range(4), 2):
                a = prod(factors[i] for i in pair)
                b = prod(factors[i] for i in range(4) if i not in pair)
                row = 33*a*b*b//10
                column = (18*a*a*b+1)//8
                fifth = max(a*u_cap, (b*u_cap+1)//8)
                cap = max(cap, min(row, column, fifth))
            if cap >= LIMIT:
                raise ValueError(f"bound fails for {(q,r,s)}: {cap}")
            maxima = list(map(max, maxima, (s, t_cap, u_cap, cap)))
    return triples, tuple(maxima)


if __name__ == "__main__":
    result = check()
    print(result)
    if result != (14896, (4057, 78073, 255307010, 93374886281737)):
        raise ValueError("coverage mismatch")
