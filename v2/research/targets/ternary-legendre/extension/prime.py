"""Necessary norm conditions at 53, including a conservative primality test."""

from math import gcd, isqrt
import subprocess
import sys
from reflect import parameters


def trial(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def lcm_to(limit):
    x = 1
    for k in range(2, limit):
        x *= k // gcd(x, k)
    return x


SMALL = [q for q in range(2, 500) if trial(q)]
EXPONENTS = [lcm_to(b) for b in (100, 500)]
MINUS = [q for q in range(105, 10000, 106) if trial(q)]


def partial(n):
    """Return a list of proved prime factors of n, retaining multiplicity."""
    if n == 1:
        return []
    if n < 500**2:
        return [n] if trial(n) else []
    if pow(2, n - 1, n) == 1:
        return [n] if prove(n) else []
    for e in EXPONENTS:
        d = gcd(pow(2, e, n) - 1, n)
        if 1 < d < n:
            return partial(d) + partial(n // d)
    return []


def prove(n):
    """True certifies a prime by trial division or Pocklington's criterion."""
    if n < 500**2:
        return trial(n)
    rest = n - 1
    factors = []
    for q in SMALL:
        while rest % q == 0:
            factors.append(q)
            rest //= q
        if rest * rest < n - 1:
            break
    if rest * rest >= n - 1:
        factors += partial(rest)
    certified = 1
    for q in sorted(set(factors), reverse=True):
        if any(gcd(pow(a, (n - 1) // q, n) - 1, n) == 1 and pow(a, n - 1, n) == 1
               for a in (2, 3, 5, 7)):
            certified *= q**factors.count(q)
            if certified**2 > n:
                return True
    return False


def excluded(n):
    for q in MINUS:
        while n % q == 0:
            n //= q
    if n == 1:
        return True
    return n % 53 == 52 and pow(2, n - 1, n) == 1 and prove(n)


def run(binary):
    data = subprocess.run([binary], input=parameters(53), text=True,
                          stdout=subprocess.PIPE, check=True).stdout.splitlines()
    p, sets, orbits, words, first, total = map(int, data[0].split())
    tested, outside, inert, how_many, kept = map(int, data[1].split())
    if (p != 53 or sets != 1562275 or orbits != 60115 or words != 1461395650
            or first != 295804080 or total != tested or total != outside + inert + kept
            or kept != len(data) - 2):
        raise ValueError("unexpected coverage")
    print(f"{total} profiles, {outside} outside the norm bound, "
          f"{inert} fail parity at {how_many} inert primes, {kept} remain", flush=True)
    blocked = 0
    for row in data[2:]:
        hi, lo = map(int, row.split())
        n = (hi << 64) + lo
        if not 0 < n <= 18**26 or n % 53 != 52:
            raise ValueError("invalid norm")
        blocked += excluded(n)
    if (total, outside, inert, how_many, kept, blocked) != (
            1254122, 211286, 197722, 50, 845114, 15319):
        raise ValueError("changed norm-filter result")
    print(f"{blocked} further exclusions by the common ideal, {kept-blocked} remain")


if __name__ == "__main__":
    run(sys.argv[1])
