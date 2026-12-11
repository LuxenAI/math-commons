"""Recover the partition of a balanced primitive-zero row from any one color."""
from itertools import combinations
from math import comb


def need(ok, message):
    if not ok:
        raise ValueError(message)


def mask(sites):
    return sum(1 << j for j in sites)


def convolution(u, a, p):
    full = (1 << p)-1
    result = 0
    while a:
        bit = a & -a
        shift = bit.bit_length()-1
        result ^= ((u << shift) & full) | (u >> (p-shift))
        a ^= bit
    return result


def reconstruct(m, p, q):
    full = (1 << p)-1
    n = full ^ q ^ 1
    qm, nm = convolution(q,m,p), convolution(n,m,p)
    h = (p+1)//3
    if m.bit_count() == h-1:
        a,b,c = m, full ^ qm, full ^ nm
    elif m.bit_count() == h:
        if not (qm & m):
            a,b,c = full ^ nm, m, qm
        elif not (nm & m):
            a,b,c = full ^ qm, m, nm
        else:
            return None
    else:
        return None
    if a & b or a & c or b & c or (a | b | c) != full:
        return None
    if [a.bit_count(),b.bit_count(),c.bit_count()] != [h-1,h,h]:
        return None
    return a,min(b,c),max(b,c)


def field_product(a,b,p):
    result = 0
    phi = (1 << p)-1
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a >> (p-1):
            a ^= phi
    return result


def field_power(x,n,p):
    result = 1
    while n:
        if n & 1:
            result = field_product(result,x,p)
        x = field_product(x,x,p)
        n >>= 1
    return result


def alphabet(p):
    # Choose cube roots from the field group independently of the mask identity.
    for b in range(2,100):
        u = field_power(b, ((1 << (p-1))-1)//3, p)
        if u != 1:
            v = field_product(u,u,p)
            need(u ^ v == 1, "alphabet")
            return 1,u,v
    raise ValueError("cube-root generator")


def evaluate(colors, letters, p):
    value = 0
    for j in reversed(range(p)):
        value = field_product(value,2,p)
        value ^= letters[next(c for c, sites in enumerate(colors) if sites >> j & 1)]
    return value


def small_control():
    p = 11
    full = (1 << p)-1
    q = mask({j*j % p for j in range(1,p)})
    one,u,v = alphabet(p)
    singular = set()
    checked = 0
    for sites in combinations(range(p),3):
        a = mask(sites)
        free = [j for j in range(p) if not (a >> j & 1)]
        for second in combinations(free,4):
            b = mask(second)
            c = full ^ a ^ b
            if b > c:
                continue
            partition = (a,b,c)
            checked += 1
            vanishes = [evaluate(partition, x, p) == 0 for x in ((one,u,v),(one,v,u))]
            need(sum(vanishes) < 2, "double primitive zero")
            if any(vanishes):
                singular.add(partition)
    for weight in (3,4):
        observed = {}
        for partition in singular:
            for m in partition:
                if m.bit_count() == weight:
                    need(m not in observed, "one mask determines two singular partitions")
                    observed[m] = partition
        for sites in combinations(range(p),weight):
            m = mask(sites)
            need(reconstruct(m,p,q) == observed.get(m), "direct field census")
    need(checked == comb(11,3)*comb(8,4)//2, "balanced partition count")
    print("Period 11:", checked, "unlabelled balanced partitions,", len(singular), "singular")


def affine(m,s,t,p):
    return mask((s*j+t)%p for j in range(p) if m >> j & 1)


def target_control():
    p = 59
    q = mask({j*j % p for j in range(1,p)})
    for radii in combinations(range(1,30),9):
        a = 1 | mask(j for r in radii for j in (r,p-r))
        partition = reconstruct(a,p,q)
        if partition is not None:
            break
    else:
        raise ValueError("missing singular row fixture")
    one,u,v = alphabet(p)
    need(sum(evaluate(partition, letters,p) == 0 for letters in ((one,u,v),(one,v,u))) == 1,
         "physical singular row")
    a,b,c = partition
    need(affine(a,-1,0,p) == a and affine(b,-1,0,p) == c, "reflected fixture")
    for s in range(1,p):
        for t in (0,1,37):
            aa,bb,cc = (affine(m,s,t,p) for m in partition)
            transformed = aa,min(bb,cc),max(bb,cc)
            for m in transformed:
                need(reconstruct(m,p,q) == transformed, "affine recovery")
    print("Period 59: singular row masks", *partition, "verified from all three colors")


if __name__ == "__main__":
    small_control()
    target_control()
