"""Verify the sharp 59th cyclotomic phase and word bounds with standard Python."""
import gzip
from hashlib import sha256
from pathlib import Path

from characters59 import CHI, FREQ, OUT, P, cheap, coefficient, controls, prime, root

FIELD = 16036673
WORD = 16049063
SOURCE = "11100121121222110220200122011000001002110220200122211212210"
EXAMPLE = "".join(SOURCE[(42*i+18) % P] for i in range(P))
CERT = Path(__file__).with_name("sharp59.txt.gz")


def check(test, why):
    if not test:
        raise ArithmeticError(why)


def supports():
    # All possible odd residue degrees are 1 and 29.
    check(2**29 > WORD and pow(2, 29, P) == P-1, "degree control")
    qs = [q for q in range(1+2*P, WORD+1, 2*P) if prime(q)]
    check(len(qs) == 17739 and qs[0] == 709 and qs[-1] == WORD, "prime list")
    check(qs[0]**3 > WORD, "three or more prime factors possible")
    values = {q: cheap(q) for q in qs}
    singles = [q for q in qs if values[q] == (0, 0)]
    pairs = []
    total = repeats = 0
    for i, q in enumerate(qs):
        if q*q > WORD:
            break
        for r in qs[i:]:
            if q*r > WORD:
                break
            total += 1
            repeats += q == r
            # Normalize the first numerator prime to index 1.
            for j in FREQ:
                if q == r and j == P-1:
                    continue  # conjugate factors cancel
                if all((values[q][k]+values[r][k]*CHI[j][k]) % OUT[k] == 0
                       for k in (0, 1)):
                    pairs.append((q, r, j))
    needed = sorted(set(singles) | {s for q, r, j in pairs for s in (q, r)})
    stats = len(qs), total, repeats, total*58-repeats, len(singles), len(pairs), len(needed)
    check(stats == (17739, 187, 10, 10836, 111, 60, 144), "support coverage")
    print("primes, pairs, repeats, relative indices, fast survivors and vectors", *stats)
    return values, singles, pairs, needed


def verify_supports(path=CERT):
    values, singles, pairs, needed = supports()
    digest = sha256()
    final = {}
    with gzip.open(path, "rt", encoding="ascii") as src:
        for expected in needed:
            q, *v = map(int, next(src).split())
            check(q == expected, "incorrect certificate coverage")
            c = coefficient(q, v)
            check(c[:2] == values[q], "inconsistent characters")
            final[q] = c[2]
            digest.update(f"{q} {c[0]} {c[1]} {c[2]}\n".encode("ascii"))
        check(not src.read(), "trailing certificate data")
    check([q for q in singles if not final[q]] == [FIELD, WORD], "single-prime result")
    for q, r, j in pairs:
        check((final[q]+final[r]*CHI[j][2]) % 233, f"surviving pair {q} {r} {j}")
    check(digest.hexdigest() == "edaba8eae79e27540651429830f482db428ae6275a698b7a243be4d05c6431bc",
          "incorrect coordinate digest")
    print("verified coordinate SHA256", digest.hexdigest())


def phase(q, seed):
    r = root(q)
    b = [(seed*pow(r, i, q)+q//2) % q-q//2 for i in range(P)]
    check(sum(b) == q and seed % q, "invalid lift")
    for j in range(P):
        check(sum(b[i]*b[(i+j) % P] for i in range(P)) == (q*q if j == 0 else 0),
              "incorrect cyclic norm")
    print("denominator, root, seed", q, r, seed)
    return b


def basis(q, b):
    # Every indicator is in the kernel of this matrix modulo 5.
    a = [[(b[(i+j) % P]-q*(i == j)) % 5 for j in range(P)] for i in range(P)]
    pivots = []
    for j in range(P):
        r = len(pivots)
        k = next((i for i in range(r, P) if a[i][j]), None)
        if k is None:
            continue
        pivots.append(j)
        a[r], a[k] = a[k], a[r]
        inv = pow(a[r][j], -1, 5)
        a[r] = [x*inv % 5 for x in a[r]]
        for i in range(P):
            t = a[i][j]
            if t and i != r:
                a[i] = [(x-t*y) % 5 for x, y in zip(a[i], a[r])]
    free = [i for i in range(P) if i not in pivots]
    check(len(pivots) == 29, "rank control")
    return free, [(j, [-a[i][k] % 5 for k in free]) for i, j in enumerate(pivots)]


def sums(row):
    a = [0]
    for t in row:
        a += [x+t for x in a]
    return a


def exact(mask, q, b):
    indices = [j for j in range(P) if (mask >> j) & 1]
    return all(sum(b[(i+j) % P] for j in indices) == q*((mask >> i) & 1)
               for i in range(P))


def indicators(q, b):
    free, rows = basis(q, b)
    bits = [1 << i for i in free]
    left, right = sums(bits[:15]), sums(bits[15:])
    pool = dict.fromkeys(range(len(left)), (1 << len(right))-1)
    data = []
    for j, row in rows:
        lo = bytes(x % 5 for x in sums(row[:15]))
        hi = bytes(x % 5 for x in sums(row[15:]))
        data.append((1 << j, lo, hi))
        # Bit k in masks[i] marks right assignments of residue i.
        masks = [int("".join("1" if x == i else "0" for x in reversed(hi)), 2)
                 for i in range(5)]
        ok = [masks[-i % 5] | masks[(1-i) % 5] for i in range(5)]
        pool = {i: hit for i, w in pool.items() if (hit := w & ok[lo[i]])}
    result = {19: set(), 20: set()}
    count = 0
    for i, mask in pool.items():
        while mask:
            j = (mask & -mask).bit_length()-1
            mask &= mask-1
            count += 1
            x = left[i] | right[j]
            for bit, lo, hi in data:
                value = (lo[i]+hi[j]) % 5
                check(value < 2, "nonbinary pivot")
                if value:
                    x |= bit
            size = bin(x).count("1")
            if size in result and exact(x, q, b):
                result[size].add(x)
    return count, result[19], result[20]


def partitions(q, b, expected):
    count, a, d = indicators(q, b)
    all_bits = (1 << P)-1
    ordered = sum(1 for z in a for f in d if not z & f and (all_bits ^ z ^ f) in d)
    stats = count, len(a), len(d), ordered
    check(stats == expected, "unexpected indicator counts")
    print("mod-5 binary vectors, weight 19, weight 20, ordered partitions", *stats)


def word(q, b):
    check(len(EXAMPLE) == P and [EXAMPLE.count(c) for c in "012"] == [19, 20, 20],
          "composition")
    for c in "012":
        mask = sum(1 << i for i, d in enumerate(EXAMPLE) if d == c)
        check(exact(mask, q, b), "wrong phase")
    print("attaining word", EXAMPLE)
    w = list(map(int, EXAMPLE))
    for k in range(P):
        check(any(w[i] != w[(k-i) % P] for i in range(P)), "reflection")
        diffs = [(w[i]-w[(i+k) % P]) % 3 for i in range(P)]
        check(diffs.count(1) == diffs.count(2), "nonreal correlation")


def main():
    controls()
    verify_supports()
    b = phase(FIELD, -1235)
    partitions(FIELD, b, (139730, 1368, 1001, 0))
    b = phase(WORD, 260)
    partitions(WORD, b, (183256, 1996, 3684, 80612))
    word(WORD, b)
    print("field and word minimum denominator norms", FIELD, WORD)


if __name__ == "__main__":
    main()
