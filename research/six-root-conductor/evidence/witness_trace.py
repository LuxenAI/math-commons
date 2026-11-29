"""Compute the stabilizer and conductor through exact character traces."""
from math import gcd
from functools import lru_cache


@lru_cache(None)
def mobius(n):
    if n == 1:
        return 1
    return -sum(mobius(j) for j in range(1, n) if n % j == 0)


def verify(n, terms):
    units = [u for u in range(n) if gcd(n, u) == 1]
    # Tr(zeta_n^t) = sum_{d|gcd(n,t)} d*mu(n/d).
    def trace(t):
        return sum(d * mobius(n // d) for d in range(1, gcd(n, t)+1)
                   if n % d == 0 and t % d == 0)
    traces = [trace(t) for t in range(n)]
    def fixes(u):
        diff = [(a, 1) for a in terms] + [(u*a % n, -1) for a in terms]
        # The trace of diff * conjugate(diff) is a sum of nonnegative squares.
        return sum(s*v*traces[(a-b)%n] for a,s in diff for b,v in diff) == 0
    stabilizer = {u for u in units if fixes(u)}
    conductor = next(d for d in range(1, n+1) if n % d == 0 and
                     all(u in stabilizer for u in units if (u-1) % d == 0))
    assert conductor == n and len(stabilizer) == 12
    print(f"modulus={n} exponents={terms} conductor={conductor}",
          f"field_degree={len(units)//len(stabilizer)} deficiency={len(stabilizer)}")


if __name__ == '__main__':
    # The five 140th roots for a plus zeta_13.
    verify(1820, [13*e for e in [5, 7, 45, 63, 125]] + [140])
    # i*(zeta_6 + zeta_7 + zeta_7^2 + zeta_7^4) plus zeta_13^(+-1).
    verify(1092, [273+182, 273+156, 273+312, 273+624, 84, 1092-84])
    # i*(zeta_6 + zeta_5 + zeta_5^-1) plus the quadratic period of 7.
    verify(420, [105+70, 105+84, 105-84, 60, 120, 240])
