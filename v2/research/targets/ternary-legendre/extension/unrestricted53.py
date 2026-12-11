"""Mod-three controls for unrestricted length-53 ternary Legendre pairs.

Run with --sparse to classify possible circular relations whose two digit
filters each use at most six signed terms. This tests the necessary modular
identity on the filters. The default uses only small algebraic controls.
"""

import argparse
from itertools import combinations

P = 53
M = 26
MASK = (1 << M) - 1
EXP = [pow(2, i, P) for i in range(M)]
LAG = {r: i for i, x in enumerate(EXP) for r in (x, (-x) % P)}


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def cyc(a, b):
    return [sum(a[j] * b[(i-j) % P] for j in range(P)) % 3 for i in range(P)]


def rev(a):
    return a[:1] + a[:0:-1]


def rank(rows):
    rows = [list(row) for row in rows]
    found = 0
    for j in range(len(rows[0])):
        k = next((k for k in range(found, len(rows)) if rows[k][j]), None)
        if k is None:
            continue
        rows[found], rows[k] = rows[k], rows[found]
        row = [(v * pow(rows[found][j], -1, 3)) % 3 for v in rows[found]]
        for i in range(found+1, len(rows)):
            c = rows[i][j]
            if c:
                rows[i] = [(x-c*y) % 3 for x, y in zip(rows[i], row)]
        found += 1
        if found == len(rows):
            break
    return found


def controls():
    require(next(i for i in range(1, P) if pow(3, i, P) == 1) == 52, "ord_53(3)")
    # A genuine smaller pair in the general theorem. Check the directed
    # ternary difference counts before the linear rank.
    v,w = (tuple(map(int,s)) for s in ("01012212002122101","00210221111220120"))
    for s in range(1,17):
        differences = [(a[(j+s)%17]-a[j])%3 for a in (v,w) for j in range(17)]
        require([differences.count(j) for j in range(3)] == [10,12,12], "length-17 pair")
    require(rank([[a[(j-k)%17] for j in range(17)]
                  for a in (v,w) for k in range(8)])==16, "length-17 window rank")
    chi = [0] + [1 if pow(i, 26, P) == 1 else 2 for i in range(1, P)]
    require(cyc(chi, rev(chi)) == [1]+[2]*52, "Gauss multiplier")
    # These digit lists satisfy the modular norm equation only. The first is
    # an arbitrary nonzero augmentation-zero vector and the second is chi*x.
    a = [0]*P
    a[0], a[2], a[4], a[14], a[39] = 1, 2, 1, 1, 1
    b = cyc(chi, a)
    require(all((x+y) % 3 == 0 for x, y in zip(cyc(a, rev(a)), cyc(b, rev(b)))), "norm identity")
    for step, left, right in ((1, 0, 0), (17, 11, 37), (52, 48, 8)):
        rows = [[v[(j-start-k*step) % P] for j in range(P)]
                for v, start in ((a, left), (b, right)) for k in range(26)]
        require(rank(rows) == 52, "two-window rank")
    # Independent small checks of the unsigned orbit and sign-profile encoding.
    example = (0, 1, 3, 18, 42)
    for sign in (0, 1, 5, 13):
        u, v = packed_profile(example, sign)
        d = [0]*P
        for i, x in enumerate(example):
            d[x] = 2 if ((sign << 1) >> i) & 1 else 1
        coeff = cyc(d, rev(d))
        require(all(int((u>>i)&1)+2*int((v>>i)&1)==coeff[s] for i,s in enumerate(EXP)),
                "cyclic difference encoding")
        for c in range(3):
            h = canonical(*complement(u, v, c))
            require(h == min(encode([(c-coeff[EXP[(i+j)%M]]) % 3 for i in range(M)])
                             for j in range(M)), "complemented orbit encoding")
    print("Frobenius order, norm, window ranks, signed profiles and orbit encodings passed")


def shapes(n):
    """One support of each affine orbit. An ordered anchor pair becomes 0,1."""
    if n == 1:
        yield (0,)
        return
    seen = set()
    inv = [0]+[pow(x, -1, P) for x in range(1, P)]
    for tail in combinations(range(2, P), n-2):
        if tail in seen:
            continue
        support = (0, 1)+tail
        for x in support:
            for y in support:
                if x != y:
                    u = inv[(y-x) % P]
                    seen.add(tuple(sorted(t for s in support if (t := (s-x)*u % P) > 1)))
        yield support


def packed_profile(support, sign):
    """Two bitsliced masks for correlation coefficients 1,2 on 26 lags."""
    # Reverse orientation gives the same coefficient, so each unordered
    # pair contributes its product at exactly one of our 26 representatives.
    coeff = [0]*M
    minus = sign << 1
    for i, x in enumerate(support):
        for j in range(i):
            negative = ((minus>>i) ^ (minus>>j)) & 1
            coeff[LAG[(x-support[j]) % P]] += 1-2*negative
    z = encode([c % 3 for c in coeff])
    return z >> M, z & MASK


def encode(row):
    return (sum(1 << i for i,x in enumerate(row) if x==1) << M) | sum(
        1 << i for i,x in enumerate(row) if x==2)


def complement(u, v, c):
    zero = MASK ^ u ^ v
    # New entry c minus old entry, modulo three.
    return ((v, u), (zero, v), (u, zero))[c]


def canonical(u, v):
    """Choose the least simultaneous cyclic rotation of the two 26-bit masks."""
    best = (u << M) | v
    for _ in range(M-1):
        u = (u >> 1) | ((u & 1) << (M-1))
        v = (v >> 1) | ((v & 1) << (M-1))
        best = min(best, (u << M) | v)
    return best


def signed_word(support, sign, dilation=1):
    w = [0]*P
    for i,x in enumerate(support):
        w[x*dilation % P] = 2 if (sign << 1) & (1 << i) else 1
    return w


def inverse_nonprincipal(b):
    # In F3 x F_(3^52), set the principal coordinate to one, then invert.
    lift = [(x+(1-sum(b))*2) % 3 for x in b]
    require(sum(lift)%3 == 1, "principal unit lift")
    out = [1]+[0]*(P-1)
    n = 3**52-2
    while n:
        if n&1:
            out=cyc(out,lift)
        n//=2
        if n:
            lift=cyc(lift,lift)
    return out


def kernel_key(a,b):
    h=cyc(a,inverse_nonprincipal(b))
    # Pick augmentation zero in the kernel's three equivalent lifts modulo J.
    h=[(x-2*sum(h)) % 3 for x in h]
    require(cyc(h,rev(h))==[1]+[2]*(P-1), "ratio norm")
    options=[]
    for d in range(1,P):
        w=[h[d*j % P] for j in range(P)]
        for v in (w,[(-x)%3 for x in w]):
            s=bytes(v)*2
            options.append(min(s[i:i+P] for i in range(P)))
    return min(options)


def sparse():
    # Raw profiles already contain every candidate up to rotation. Index each
    # by the least joint rotation and retain one support/sign witness for joins.
    catalog = {}
    shape_counts = (1, 1, 9, 113, 1048, 8380)
    profile_counts = (1, 2, 35, 872, 16587, 265726)
    for n in range(1, 7):
        profiles = {}
        count = 0
        for support in shapes(n):
            count += 1
            for sign in range(1 << (n-1)):
                u,v = packed_profile(support,sign)
                k = canonical(u,v)
                profiles.setdefault(k, (support,sign))
        catalog[n] = profiles
        require((count,len(profiles)) == (shape_counts[n-1],profile_counts[n-1]), "orbit totals")
        print("weight", n, "support orbits", count, "profile orbits", len(profiles),flush=True)
    outcomes = {}
    survivors = set()
    for t in range(1,7):
        for s in range(1,t+1):
            c = (s+t)%3
            hits = []
            for k in catalog[s]:
                h = canonical(*complement(k>>M, k&MASK, c))
                if h in catalog[t]:
                    hits.append((k,h))
            outcomes[s,t] = len(hits)
            if hits:
                print("weights",s,t,"compatible profile orbits",len(hits),
                      "first witnesses",catalog[s][hits[0][0]],catalog[t][hits[0][1]],flush=True)
                for k,h in hits:
                    survivors.update(((s,k),(t,h)))
    print("all join counts", sorted(outcomes.items()),flush=True)
    require(all(v==(2 if s==t==6 else 0) for (s,t),v in outcomes.items()),"sparse join counts")
    print("surviving keys",sorted(survivors),flush=True)
    words=[]
    for support in shapes(6):
        for sign in range(32):
            u,v=packed_profile(support,sign)
            if (6,canonical(u,v)) in survivors:
                words.append((support,sign))
    print("signed input witnesses",words,flush=True)
    require(words==[((0,1,2,3,19,20),25),((0,1,2,7,16,39),13)], "six-term filters")
    keys=set()
    for s,i in words:
        a=signed_word(s,i)
        r=cyc(a,rev(a))
        for t,j in words:
            dilations=[]
            for d in range(1,P):
                b=signed_word(t,j,d)
                if all((x+y)%3==0 for x,y in zip(r,cyc(b,rev(b)))):
                    keys.add(kernel_key(a,b))
                    dilations.append(d)
            require(dilations==([23,30] if (s,i)==(t,j) else []), "six-term relative multipliers")
    require(len(keys)==2, "two reduced kernels")
    for k in sorted(keys):
        print("kernel",''.join(map(str,k)),"composition",[k.count(x) for x in range(3)],flush=True)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--sparse", action="store_true")
    opts = args.parse_args()
    controls()
    if opts.sparse:
        sparse()
