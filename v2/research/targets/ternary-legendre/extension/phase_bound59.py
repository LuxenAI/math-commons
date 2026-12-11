"""Enumerate length-59 nontorsion phases of bounded denominator norm."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import isqrt
from multiprocessing import Pool
from pathlib import Path

from characters59 import P, CHI, cheap, controls
from jacobi59 import generate, read_vectors

LIMIT = 10**9


def require(test, why):
    if not test:
        raise ArithmeticError(why)


def primes():
    step = 2*P
    alive = bytearray([1])*((LIMIT-1)//step+1)
    alive[0] = 0
    for p in range(3, isqrt(LIMIT)+1, 2):
        if p % P == 0:
            continue
        i = -pow(step, -1, p) % p
        if step*i+1 == p:
            i += p
        alive[i::p] = bytes((len(alive)-1-i)//p+1)
    for i, ok in enumerate(alive):
        if ok:
            yield step*i+1


def standard(terms):
    return min(tuple(sorted((r, k*pow(t, -1, P) % P) for r, k in terms))
               for s, t in terms if s == terms[0][0])


def supports():
    require(pow(2, 29, P) == P-1 and 3**29 > LIMIT and 709**4 > LIMIT,
            "residue degree or support bound")
    small = []
    options = set()
    counts = Counter()
    hits = Counter()
    h = sha256()
    for q in primes():
        c, v = cheap(q)
        counts[1] += 1
        if q*709 <= LIMIT:
            small.append((q, c, v))
        if c == v == 0:
            options.add(((q, 1),))
            hits[1] += 1
        h.update(f"{q} {c} {v}\n".encode("ascii"))
        if counts[1] % 100000 == 0:
            print(counts[1], "split primes", len(options), "singletons", flush=True)
    require(small[0][0] == 709, "least split prime")
    for i, (q, c, v) in enumerate(small):
        if q*q > LIMIT:
            break
        for j in range(i, len(small)):
            r, a, b = small[j]
            if q*r > LIMIT:
                break
            for t, (w, z, _) in CHI.items():
                if q == r and t == P-1:
                    continue
                terms = ((q, 1), (r, t))
                u, y = (c+w*a) % 3, (v+z*b) % P
                counts[2] += 1
                if u == y == 0:
                    hits[2] += 1
                    options.add(standard(terms))
                for k in range(j, len(small)):
                    s, m, n = small[k]
                    if q*r*s > LIMIT:
                        break
                    for g, (x, d, _) in CHI.items():
                        if (s == r and g < t) or (s, P-g) in terms:
                            continue
                        counts[3] += 1
                        if not ((u+x*m) % 3 or (y+d*n) % P):
                            hits[3] += 1
                            options.add(standard(terms+((s, g),)))
    need = {q for terms in options for q, _ in terms}
    print("orders", dict(counts), dict(hits), len(options), "orbits", len(need),
          "vectors", h.hexdigest(), flush=True)
    require(counts == {1: 876657, 2: 815654, 3: 39906}
            and hits == {1: 5033, 2: 4563, 3: 279}
            and (len(options), len(need)) == (9732, 6332)
            and h.hexdigest() == "4665faf21cc9b7a94a469de415710da592ee03f9fe73c3b910a0aed77be8099c",
            "changed support coverage")
    return sorted(options), need


def surviving(options, need, vectors):
    require(set(vectors) == need, "incomplete vector list")
    final = []
    h = sha256()
    for q in sorted(need):
        h.update(f"{q} {vectors[q][2]}\n".encode("ascii"))
    for terms in options:
        if sum(CHI[j][2]*vectors[q][2] for q, j in terms) % 233 == 0:
            final.append(terms)
    print("Jacobi digest", h.hexdigest(), "orbits by size",
          dict(Counter(map(len, final))), flush=True)
    require(Counter(map(len, final)) == {1: 30, 2: 20}
            and h.hexdigest() == "679f74c46f3962fd1bf08449939a062d28df19f1eb90acbbcd4118b5059e78d1",
            "changed final coordinates")
    return final


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--vectors", type=Path, nargs="+", default=[])
    p.add_argument("--generate", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    args = p.parse_args()
    controls()
    options, need = supports()
    vectors = read_vectors(args.vectors, need)
    if args.generate:
        pending = sorted(need-set(vectors))
        with args.generate.open("x") as out, Pool(args.jobs) as pool:
            for i, row in enumerate(pool.imap(generate, pending, chunksize=8), 1):
                out.write(row)
                if i % 500 == 0 or i == len(pending):
                    out.flush()
                    print(i, "of", len(pending), "generated", flush=True)
        vectors.update(read_vectors([args.generate], need))
    final = surviving(options, need, vectors)
    from real_pair59 import screen
    stats, outcomes = screen(final, True)
    require(stats == {"supports": 50, "no 19": 0, "no 20 with 19": 0,
                      "partitions": 72627, "spectral survivors": 15,
                      "tested": 10, "pass59": 0, "pass3": 3}
            and outcomes == {"odd inert": 6, "small denominator": 1, "size": 1,
                             "forced bound": 4, "character": 3}, "changed mate coverage")
