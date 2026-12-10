"""Integer checks for symmetry27.md, with no census or third-party dependencies."""

from itertools import combinations, product
from math import isqrt


def check(ok, message):
    if not ok:
        raise ArithmeticError(message)


def prime(p):
    return p >= 2 and all(p % d for d in range(2, isqrt(p) + 1))


def c5(x):
    return x**5 - 5*x**3 + 5*x


def f15(x):
    return x**4 - x**3 - 4*x**2 + 4*x + 1


def arithmetic():
    for x, p in ((33, 136351), (-35, 66264599)):
        value = f15(c5(x))
        check(prime(p) and p % 4 == 3 and value % p == 0 and value % (p*p),
              "expected a prime 3 mod 4 to valuation one")
        print(f"F75({x}) has prime {p} to exponent one")
    for x, factors in ((33, ((29, 4), (39509, 2))), (-35, ((1538461, 3),))):
        n = 1
        for p, k in factors:
            check(prime(p) and n % p and pow(p, k, 25) == 6 and pow(p, k, 12) == 1,
                  "invalid descent prime or Frobenius power")
            n *= p
        check(f15(x) == n, "wrong descent norm")
        print(f"F15({x}) = {n}, descent congruences checked")


def contribution(w, j):
    """Positive coefficients of W times (X^j - X^(-j)) in C_25."""
    return tuple(w[(s-j) % 25] - w[(s+j) % 25] for s in range(1, 13))


def half(w, positions):
    # Keep multiplicities. Each of four independent positive-index entries
    # of V can be 0 or +/-2 and determines its negative-index entry.
    columns = [contribution(w, j) for j in positions]
    for values in product((-2, 0, 2), repeat=len(positions)):
        vec = tuple(sum(x*y for x, y in zip(row, values)) for row in zip(*columns))
        yield vec, sum(x != 0 for x in values)


def mixed(r):
    visited = 0
    hits = []
    for plus in combinations([j for j in range(1, 13) if j != r], 3):
        visited += 1
        w = [1] + [0]*24
        for j in range(1, 13):
            w[j] = w[-j] = 0 if j == r else (1 if j in plus else -1)
        slots = [j for j in range(1, 13) if w[j] == -1]
        check(len(slots) == 8 and sum(w) == -9, "bad W assignment")
        fixed = contribution(w, r)  # V_r = 1 by simultaneous sign reversal.
        left = {}
        for vec, count in half(w, slots[:4]):
            left.setdefault(vec, []).append(count)
        for vec, count in half(w, slots[4:]):
            for sign in (-1, 1):
                want = tuple(sign*(j == 2*r) - a - b
                             for j, (a, b) in enumerate(zip(fixed, vec), 1))
                for other in left.get(want, ()):
                    equal = 7 + 2*(other + count)
                    hits.append((plus, sign, equal))
    check(visited == 165, "incomplete support list")
    expected = [((6, 7, 12), -1, 23)] if r == 1 else []
    check(hits == expected and all(25 + 3*e + 25 > 101 for _, _, e in hits),
          "mixed-reflection branch needs further analysis")
    print(f"r = {r}, {visited} supports, convolution hits {hits}, viable 0")


if __name__ == "__main__":
    arithmetic()
    mixed(1)
    mixed(5)
