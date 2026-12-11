"""Literal controls and an independent counting recursion for two mixed conjugate edits."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import combinations


def need(test, message):
    if not test:
        raise AssertionError(message)


def cyclotomic(p, value):
    if value >> (p - 1) & 1:
        return value ^ ((1 << p) - 1)
    return value


def rotate(p, value, step):
    n = step % p
    return ((value << n) & ((1 << p) - 1)) | (value >> (p - n))


def multiply(p, a, b):
    value = 0
    while b:
        bit = b & -b
        value ^= rotate(p, a, bit.bit_length() - 1)
        b ^= bit
    return value


def reverse(p, mask):
    return sum(1 << (-j % p) for j in range(p) if mask >> j & 1)


def predicted(p, b):
    """The primitive value of the exterior digit-zero mask from the middle mask."""
    l = 3
    q = b ^ rotate(p, reverse(p, b), 1) ^ l
    need(q & 3 == 3 and not (q >> ((p+1)//2) & 1), "reflection endpoints or midpoint")
    denominator = multiply(p, l, q)
    numerator = (multiply(p, l, multiply(p, b ^ l, b ^ l)) ^
                 multiply(p, 5, b) ^ multiply(p, q, 6 ^ b))
    # Binary extended Euclidean algorithm in F2[z], followed by cyclotomic reduction.
    modulus = (1 << p) - 1
    a, d, u, v = cyclotomic(p, denominator), modulus, 1, 0
    while a != 1:
        need(a != 0, "denominator is a nonunit at this control period")
        if a.bit_length() < d.bit_length():
            a, d, u, v = d, a, v, u
        shift = a.bit_length() - d.bit_length()
        a ^= d << shift
        u ^= v << shift
    while u.bit_length() >= p:
        u ^= modulus << (u.bit_length() - p)
    result = cyclotomic(p, multiply(p, numerator, u))
    need(cyclotomic(p, multiply(p, denominator, result) ^ numerator) == 0, "binary inverse")
    return result


def literal(x, z):
    """Signed winding equality, physical mod-two target, and directed integer target."""
    p = len(x)
    h = (p+1)//3
    windy = binary = exact = True
    for s in range(1, p):
        c = [0, 0, 0]
        d = [0, 0, 0]
        for j in range(p):
            c[(x[(j+s)%p] - x[j])%3] += 1
            d[(z[(j+s)%p] - z[j])%3] += 1
        windy &= c[1]-c[2] == d[1]-d[2]
        n = (c[0]+d[0], c[1]+d[2], c[2]+d[1])
        binary &= n[0]%2 == n[1]%2 == n[2]%2
        exact &= n == (2*h-2, 2*h, 2*h)
    return windy, binary, exact


def transfer(p, a, b):
    m = p // 2
    u, area, asym = 1, 0, 0
    for j in range(1, m):
        left, right = (-j)%p, j+1
        bl, br = b >> left & 1, b >> right & 1
        k = (a >> left & 1) + (a >> right & 1)
        if k + bl != u:
            return False, 0
        u = k + br
        area += u-1
        asym += bl != br
    center = m+1
    ok = u == 2*(a >> center & 1) + (b >> center & 1)
    if ok:
        need(area == 0, "unequal exterior counts")
        need((2*sum(j for j in range(p) if (b>>j)&1) - (p+1)//3 + 1) % p == 0,
             "middle color centroid")
    return ok, asym


def census(p):
    h = (p+1)//3
    m = p//2

    @lru_cache(None)
    def suffix(j, u, na, nb):
        if max(na,nb)>h-1 or min(na,nb)<0:
            return ()
        if j == m:
            return ((0,1),) if (na+(u==2),nb+(u==1)) == (h-1,h-1) else ()
        counts = Counter()
        for left in range(3):
            for right in range(3):
                a = int(left==0) + int(right==0)
                b = int(left==1) + int(right==1)
                if a+(left==1) != u:
                    continue
                for k, n in suffix(j+1,a+(right==1),na+a,nb+b):
                    counts[k+int((left==1)!=(right==1))] += n
        return tuple(sorted(counts.items()))

    return dict(suffix(1,1,0,0))


def controls(p):
    h = (p+1)//3
    sites = set(range(2,p))
    counts, parity, exact = Counter(), Counter(), Counter()
    for middle in combinations(sorted(sites),h-1):
        b = sum(1<<i for i in middle)
        expected = predicted(p,b)
        for outer in combinations(sorted(sites-set(middle)),h-1):
            a = sum(1<<i for i in outer)
            x = [0,1] + [0 if a>>i&1 else 1 if b>>i&1 else 2 for i in range(2,p)]
            z = [1,2] + x[2:]
            windy, mod2, pair = literal(x,z)
            ok, k = transfer(p,a,b)
            need(ok == windy, "transfer and directed winding disagree")
            if not ok:
                continue
            counts[k] += 1
            need((cyclotomic(p,a) == expected) == mod2, "polynomial elimination and physical norm disagree")
            if mod2:
                parity[k] += 1
            if pair:
                exact[k] += 1
    need(dict(counts) == census(p), "literal and transfer counts disagree")
    print(p,"winding",dict(counts),"binary",dict(parity),"exact",dict(exact))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--controls",action="store_true")
    parser.add_argument("--period",type=int,choices=(5,11,17,53,59))
    args = parser.parse_args()
    if args.controls:
        for length in (5,11):
            controls(length)
    if args.period:
        print(args.period, census(args.period))
