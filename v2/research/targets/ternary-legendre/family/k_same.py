"""Exact square-free (3,3) replay when the two largest primes both divide d."""

from bisect import bisect_right
from hashlib import sha256
from itertools import combinations
from math import isqrt

LIMIT = 8*97*140


def sieve():
    prime = bytearray([1])*(LIMIT+1)
    prime[:2] = bytes(2)
    for v in range(2, isqrt(LIMIT)+1):
        if prime[v]:
            prime[v*v::v] = bytes((LIMIT-v*v)//v+1)
    return prime, [i for i in range(2, LIMIT+1) if prime[i]]


def triples(primes):
    for q, r in combinations([i for i in primes if 5 <= i <= 97 and i != 17], 2):
        if q > 59:
            break
        for s in primes[bisect_right(primes, r):bisect_right(primes, 140*q-1)]:
            if s == 17:
                continue
            if (17*(q-1)*(r-1)*(s-1)**4 >= 16*q*r*s**4
                    or 34*(r-1)*(s-1)**4 >= 33*r*s**4):
                break
            yield q, r, s


def split(n, primes):
    """The smallest prime factor of a composite n below LIMIT squared."""
    if not 1 < n < LIMIT**2:
        raise ValueError("cofactor outside the sieve")
    for u in primes:
        if u*u > n:
            break
        if n % u == 0:
            return u, n//u
    return 1, n


def possible(t, f, g, l3):
    """Test f^2 x + g^2 y = L/3, x,y positive, 3x = g^2 mod t."""
    x = l3*pow(f*f, -1, g*g) % (g*g)
    if x == 0:
        x = g*g
    while f*f*x < l3:
        if (3*x-g*g) % t == 0:
            return True
        x += g*g
    return False


def check():
    prime, primes = sieve()
    count = progressions = fourth = coprime = tested = 0
    profiles = []
    for q, r, s in triples(primes):
        count += 1
        for m in (q, r, s):
            a = q*r*s//m
            low = max(s, 10**8//a)
            high = (8*a-1)//m
            if low >= high:
                continue
            for e in (-1, 1):
                # k=a*t == -e mod 24. Also 8*a*t == -e mod m.
                c = -e*pow(a, -1, 24) % 24
                h = -e*pow(8*a, -1, m) % m
                step = 24*m
                start = c + 24*((h-c)*pow(24, -1, m) % m)
                start += ((low-start)//step+1)*step
                for t in range(start, high+1, step):
                    progressions += 1
                    if t == 17 or not prime[t]:
                        continue
                    fourth += 1
                    k = a*t
                    d = 8*k+e
                    if not (t > s and k > 10**8 and (k+e) % 24 == d % m == 0):
                        raise ValueError("invalid CRT step")
                    if d % 17 == 0:
                        continue
                    coprime += 1
                    u, v = split(d//m, primes)
                    if not (t < u < v < LIMIT and prime[v]):
                        continue
                    if m*u*v != d or (34*k*d+2) % 3:
                        raise ValueError("invalid factorization or energy")
                    profiles.append((q, r, s, t, u, v))
                    for f in (m, u, v):
                        tested += 1
                        if possible(t, f, d//f, (34*k*d+2)//3):
                            raise ValueError(f"surviving projection: {(k,d,t,f)}")
    digest = sha256()
    for row in sorted(profiles):
        digest.update((" ".join(map(str, row))+"\n").encode("ascii"))
    return (count, progressions, fourth, coprime, len(profiles), tested), digest.hexdigest()


if __name__ == "__main__":
    counts, digest = check()
    print(counts, digest)
    if counts != (14896, 770582, 278683, 261257, 2624, 7872):
        raise ValueError("coverage mismatch")
    if digest != "cc890f17087cdc77564b9c860ea99747aa2966e8de11b3f91815e58449185420":
        raise ValueError("candidate digest mismatch")
