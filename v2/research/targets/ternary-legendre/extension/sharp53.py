"""Check the exact norm-one height minimum in Q(zeta_53), no external libraries."""

import gzip
from hashlib import sha256
from pathlib import Path

from jacobi53 import CHI, MOD, P, certified, coefficient, controls

BOUND = 2965351
WORD = "10010112010221100200222122101110012112220220010201122"


def determinant_at_53():
    # Columns of 1-X^53 on Z[X]/(1-X+X^3).
    cols = []
    for j in range(3):
        basis = [int(i == j) for i in range(3)]
        a, b, c = basis
        for _ in range(P):
            a, b, c = -c, a+c, b
        cols.append([x-y for x, y in zip(basis, [a, b, c])])
    (a, b, c), (d, e, f), (g, h, i) = cols
    return a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)


def attainment():
    if determinant_at_53() != BOUND or not certified(BOUND) or BOUND % P != 1:
        raise ArithmeticError("norm control failed")
    if len(WORD) != P or [WORD.count(c) for c in "012"] != [17, 18, 18]:
        raise ArithmeticError("wrong composition")
    if any(all(WORD[i] == WORD[(k-i) % P] for i in range(P)) for k in range(P)):
        raise ArithmeticError("reflection in the example")
    centers = set(range(P))
    for c in "012":
        v = [int(x == c) for x in WORD]
        # v * conjugate(f) = X^k f * conjugate(v), with one k for all classes.
        lhs = [v[i]-v[(i+1) % P]+v[(i+3) % P] for i in range(P)]
        centers = {k for k in centers if all(t == lhs[(k-i) % P] for i, t in enumerate(lhs))}
    if len(centers) != 1:
        raise ArithmeticError("common phase not established")
    for s in range(1, P):
        counts = [0]*3
        for i in range(P):
            counts[(int(WORD[i])-int(WORD[(i+s) % P])) % 3] += 1
        if counts[1] != counts[2]:
            raise ArithmeticError("nonreal correlation")
    return centers.pop()


def primes():
    return [q for q in range(107, BOUND+1, 2*P) if certified(q)]


def main():
    controls()
    if any(pow(q, 13, P) == 1 for q in (2, 3)) or 5**13 <= BOUND:
        raise ArithmeticError("degree-13 reduction failed")
    qs = primes()
    if len(qs) != 4110 or qs[:2] != [107, 743] or qs[-1] != BOUND:
        raise ArithmeticError("prime coverage failed")
    values = {}
    digest = sha256()
    with gzip.open(Path(__file__).with_name("sharp53.txt.gz"), "rt", encoding="ascii") as src:
        for expected in qs:
            q, *v = map(int, next(src).split())
            if q != expected:
                raise ArithmeticError("unexpected prime in the certificate")
            values[q] = coefficient(q, v)
            digest.update(f"{q} {values[q]}\n".encode("ascii"))
        if src.read():
            raise ArithmeticError("trailing data")
    print("Verified", len(qs), "generators, coefficient SHA256", digest.hexdigest())
    if [q for q in qs if values[q] == 0] != [BOUND]:
        raise ArithmeticError("unexpected single-prime possibility")
    checked = 0
    for i, q in enumerate(qs):
        if q*q > BOUND:
            break
        for r in qs[i:]:
            if q*r > BOUND:
                break
            checked += 1
            for j, weight in CHI.items():
                if (values[q] + values[r]*weight) % MOD == 0 and (q != r or j != P-1):
                    raise ArithmeticError(f"unexpected mass-two pattern {q} {r} {j}")
    if 107**4 <= BOUND or 107**2*743 <= BOUND:
        raise ArithmeticError("unexpected longer pattern")
    if any((1+x+y) % MOD == 0 for x in CHI.values() for y in CHI.values()):
        raise ArithmeticError("unexpected mass-three pattern")
    print(checked, "prime pairs and 2704 ordered triples of indices checked")
    print("Minimum denominator norm", BOUND, "attained with shift", attainment())


if __name__ == "__main__":
    main()
