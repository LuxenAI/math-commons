"""Quadratic norm controls at 17,29,41 and a non-affine real-pair sieve at 53.

Run python3 -B angular-general.py with Python 3.12 and python-flint 0.9.0.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from math import prod

from flint import fmpz, fmpz_mat

from affine53_norm import parameters
from angular53 import CLASSES, reduced
from angular53_kummer import prepare
from factor53 import certified
from ideals53 import degree, places
from jacobi53 import CHI, MOD
from real_pair import mate_coefficient, mate_norm

P = 53
LAGS = [pow(2, i, P) for i in range(26)]
QUOTIENT = 86_947_452
R_MIN_EXCLUSIVE = 317_292_557


def need(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def degree_real(q):
    f = degree(q % P)
    return f if f % 2 else f//2


@lru_cache(maxsize=16_384)
def quadratic_class(q):
    """Prime over q in Q(sqrt(-159)), now allowing every splitting residue."""
    if q == 2:
        return 1
    b = int(fmpz(-159 % q).sqrtmod(q))
    need((b*b+159) % q == 0, "wrong split root")
    if b % 2 == 0:
        b += q
    return CLASSES[reduced(q, b)] % 5


def quadratic_possible(factors, denominator):
    """All real residue degrees at p=53. Supply the known complete factors of N."""
    states = {0}
    for q, e in factors.items():
        if q in (3, P):
            return False
        a = e
        while denominator % q == 0:
            denominator //= q
            a -= 1
        f = degree_real(q)
        need(a >= 0 and a % f == 0, "residual norm exponent")
        if not a:
            continue
        if q == 2:
            # E is a unit at the unique real place, of degree 26.
            shifts = (-a, a)
        elif (q % 3 == 1) != (pow(q, 26, P) == 1):
            if a % 2:
                return False
            continue
        else:
            shifts = range(-a, a+1, 2*f)
        c = quadratic_class(q)
        states = {(x+s*c) % 5 for x in states for s in shifts}
    need(denominator == 1, "unknown divisor prime")
    return 0 in states


def screened_phases(d):
    """Return three successively filtered lists of phases for 18-sum d_i e_(2^i)."""
    levels = [[], [], []]
    n = mate_norm(d)
    if not 0 < n <= 18**26:
        return levels
    fs = {int(q): int(e) for q, e in fmpz(n).factor()}
    need(prod(q**e for q, e in fs.items()) == n and all(map(certified, fs)), "factorization")
    if 3 in fs or P in fs:
        return levels
    if any(q % 3 == 2 and q % P != 1 and e % 2 for q, e in fs.items()):
        return levels
    forced = prod(q**e for q, e in fs.items() if q % 3 == 2 and degree_real(q) % 2)
    active = [v for q, e in sorted(fs.items()) if q % P == 1 for v in places(q, e, d)]
    kummer = prepare(fs, d) if all(q % P in (1, P-1) for q in fs) else None
    choices = [range(-e, e+1, 2 if q % 3 == 2 else 1) for q, _, e in active]
    for values in product(*choices):
        terms = tuple((q, j, t) for (q, j, _), t in zip(active, values) if t)
        if not terms or terms[0][-1] < 0:
            continue
        r = prod(q**abs(t) for q, _, t in terms)
        extra = prod(q**abs(t) for q, _, t in terms if q % 3 != 2)
        if r <= R_MIN_EXCLUSIVE or r % 3 != n % 3 or n < QUOTIENT*forced*extra:
            continue
        levels[0].append(terms)
        if not quadratic_possible(fs, r):
            continue
        levels[1].append(terms)
        if kummer is None or kummer(terms):
            levels[2].append(terms)
    return levels


def sparse():
    for a in range(1, 9):
        for j in range(1, 14):
            d = [0]*26
            d[0], d[j] = -a, a
            yield "two", tuple(d)
    for a in range(1, 8):
        for b in range(1, 9-a):
            for i, j in combinations(range(1, 26), 2):
                d = [0]*26
                d[0], d[i], d[j] = -a-b, a, b
                yield "three", tuple(d)


def four_units():
    seen = set()
    for i in range(1, 26):
        for j, k in combinations([x for x in range(1, 26) if x != i], 2):
            d = [0]*26
            d[0] = d[i] = 1
            d[j] = d[k] = -1
            seen.add(max(tuple(v[t:]+v[:t]) for v in (d, [-y for y in d]) for t in range(26)))
    return (("four unit", d) for d in sorted(seen))


def sweep():
    from itertools import chain
    cosines = parameters()
    grid = [[cosines[k*h % P] for h in LAGS] for k in LAGS]
    counts = {kind: Counter() for kind in ("two", "three", "four unit")}
    final = []
    for kind, d in chain(sparse(), four_units()):
        stats = counts[kind]
        stats["all"] += 1
        slots = [(i, x) for i, x in enumerate(d) if x]
        l1 = sum(abs(x) for _, x in slots)
        if any(2*abs(sum(row[i]*x for i, x in slots))-l1 >= 2*256*18 for row in grid):
            continue
        stats["spectrum"] += 1
        left = screened_phases(d)
        if not left[0]:
            continue
        right = screened_phases(tuple(-x for x in d))
        for key, a, b in zip(("ordinary", "quadratic", "angular 53"), left, right):
            stats[key] += int(bool(a and b))
        if left[2] and right[2]:
            # Excluding the side with fewer candidates excludes the pair.
            supports = min((left[2], right[2]), key=len)
            values = [sum(t*CHI[j]*mate_coefficient(q) for q, j, t in s) % MOD for s in supports]
            need(all(values), f"unresolved non-affine profile {slots}")
            final.append((slots, values))
    expected = {"two": (104, 53, 0, 0, 0), "three": (8400, 2555, 93, 14, 3),
                "four unit": (1734, 1734, 75, 11, 0)}
    for kind, stats in counts.items():
        row = tuple(stats[k] for k in ("all", "spectrum", "ordinary", "quadratic", "angular 53"))
        print(kind, *row, 0)
        need(row == expected[kind], "coverage changed")
    print("final ordinary character checks", final)
    need(len(final) == 3 and sorted(sorted(vals) for _, vals in final)
         == [[2441, 4864], [2905], [3934, 4176]], "changed final survivors")


def centered_control(p, e_pos, f_pos):
    """Norm computed from the three actual indicator classes by a real-field determinant."""
    e = {0}|set(e_pos)|{-j % p for j in e_pos}
    f = set(f_pos)|{-j % p for j in f_pos}
    need(not e & f and len(e)+1 == len(f) == p-len(e)-len(f), "control composition")
    a = [sum((j+s) % p in e for j in e)+sum((j+s) % p in f for j in f)
         +sum((j+s) % p in e for j in f) for s in range(p)]
    need(a[1:] == a[:0:-1], "control reality")
    m = p//2
    rows = []
    for k in range(1, m+1):
        v = [0]*(m+1)
        v[k] = a[0]
        for j in range(1, m+1):
            for i in ((k+j) % p, (k-j) % p):
                v[min(i, p-i)] += a[j]
        rows.append([y-2*v[0] for y in v[1:]])
    return int(fmpz_mat(rows).det())


def controls():
    records = ((17, (1, 2), (3, 4, 6), 14704, 196, 20),
               (29, range(1, 5), (5, 6, 10, 12, 13), 9250612849, 91442, 18144),
               (41, range(1, 7), (7, 8, 9, 10, 11, 12, 14), 40225433247, 42355, 1251))
    for p, e, f, expected, a, b in records:
        n = centered_control(p, e, f)
        need(n == expected, "control norm")
        while n % 3 == 0:
            n //= 3
        need(4*n == a*a+3*p*b*b and (a-b) % 2 == 0, "general norm form")
    need(degree_real(5) == 26 and not quadratic_possible({5: 26}, 1), "degree-26 control")
    need(degree_real(7) == 13 and not quadratic_possible({7: 13}, 1), "degree-13 control")
    print("three represented control norms and two residue-degree exclusions checked")


if __name__ == "__main__":
    controls()
    sweep()
