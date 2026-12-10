"""Exact layer and Fourier checks for the pair-homogeneous C37 exclusion.

Python 3.9+ standard library. No run data, group database or solver is used.
The final permutation-group argument is in README.md.
"""
from fractions import Fraction
from math import comb, gcd, lcm, prod

# d -> (first n tested, interpolation nodes excluding every n >= last node)
CASES = {
    2: (4, [0, 2, 4]),
    3: (7, [0, 2, 5, 7]),
    4: (10, [0, 2, 5, 9, 11]),
    5: (14, [0, 2, 6, 10, 14, 16]),
    6: (19, [0, 2, 6, 11, 16, 20, 22]),
    7: (24, [0, 2, 6, 12, 18, 24, 28, 30]),
    8: (30, [0, 2, 6, 12, 20, 27, 33, 37, 39]),
    9: (37, [0, 2, 6, 12, 20, 28, 36, 42, 46, 48]),
}


def require(ok):
    if not ok:
        raise ValueError("certificate mismatch")


def lagrange(nodes, k, x):
    others = [j for j in nodes if j != k]
    return Fraction(prod(x - j for j in others), prod(k - j for j in others))


def modular_obstruction(n, d):
    r = n // gcd(n, lcm(*range(1, d + 1)))
    s = (n - 1) // gcd(n - 1, lcm(*range(1, d)))
    return r > 1 and s > 2


def profiles(n, d, strength=2):
    """Enumerate all layer means passing the incidence and polynomial tests."""
    require(strength in (1, 2))
    den = [gcd(*(comb(n-i, k-i) for i in range(min(k, strength) + 1)))
           for k in range(n+1)]
    nodes = sorted(range(n+1), key=lambda k: (den[k], min(k, n-k), k))[:d+1]
    require(0 in nodes and 1 in nodes)
    free = [k for k in nodes if k not in (0, 1)]
    rows = []
    for x in range(n+1):
        if x in nodes:
            continue
        coeff = {k: lagrange(nodes, k, x) * den[x] / den[k] for k in nodes}
        scale = lcm(*(v.denominator for v in coeff.values()))
        ints = {k: int(v * scale) for k, v in coeff.items()}
        # The scaled row must be a multiple of scale in [0, den[x]*scale].
        rows.append((den[x]*scale, scale, ints[1], [ints[k] for k in free]))

    def visit(chosen, rows):
        i = len(chosen)
        if i == len(free):
            values = {0: 0, 1: 1, **dict(zip(free, chosen))}
            p = [sum(lagrange(nodes, k, x) * values[k] / den[k] for k in nodes)
                 for x in range(n+1)]
            require(all(0 <= y <= 1 and (y * m).denominator == 1
                        for y, m in zip(p, den)))
            yield p
            return
        low, high = 0, den[free[i]]
        for top, scale, offset, a in rows:
            # Bound the possible contribution of the remaining variables.
            ends = [b*den[k] for b, k in zip(a[i+1:], free[i+1:])]
            left = -offset - sum(max(0, v) for v in ends)
            right = top - offset - sum(min(0, v) for v in ends)
            mult = a[i]  # nonzero because x is outside the interpolation nodes
            if mult < 0:
                mult, left, right = -mult, -right, -left
            low = max(low, -((-left) // mult))
            high = min(high, right // mult)
            if low > high:
                return
        for v in range(low, high+1):
            child = []
            for top, scale, offset, a in rows:
                new = offset + a[i]*v
                if new % gcd(scale, *a[i+1:]):
                    break
                child.append((top, scale, new, a))
            else:
                yield from visit(chosen + [v], child)

    yield from visit([], rows)


def walsh_sums(p, d):
    """Sum 2^(d-1) times each Fourier level of the sign function."""
    n = len(p) - 1
    # In E[f(X)] at independent input probability z, [z^k] is the sum
    # of all degree-k coefficients of the multilinear polynomial.
    c = [comb(n, k)*sum((-1)**(k-i)*comb(k, i)*p[i] for i in range(k+1))
         for k in range(d+1)]
    require(all(a.denominator == 1 for a in c))
    return [int((2**(d-1) if j == 0 else 0) -
                (-1)**j * sum(comb(k, j) * 2**(d-k) * c[k] for k in range(j, d+1)))
            for j in range(d+1)]


def control():
    # 2-(6,3,2) blocks on a pentagon with an extra point 5.
    from itertools import combinations
    vertices = set(range(6))
    blocks = set()
    for i, j in combinations(range(5), 2):
        triple = {i, j, 5}
        blocks.add(frozenset(triple if j-i in (1, 4) else vertices - triple))
    require(all(sum({i, j} <= b for b in blocks) == 2
                for i, j in combinations(vertices, 2)))
    p = []
    for k in range(7):
        vals = [k - comb(k, 2) + sum(b <= set(s) for b in blocks)
                for s in combinations(vertices, k)]
        require(set(vals) <= {0, 1})
        p.append(Fraction(sum(vals), len(vals)))
    require(p[0] == 0 and p[1] == 1 and not modular_obstruction(6, 3))
    require(list(profiles(6, 3)) == list(profiles(6, 3, 1)) == [p])
    require(walsh_sums(p, 3) == [0, -6, 0, 10])
    print("Control (6,3) passes all arithmetic filters")


def point_transitive():
    """No pair congruence or pair incidences. Charge the constant term exactly."""
    expected = {
        4: [(1, 0)],
        5: [(1, 0), (1, 0)],
        6: [(3, 2), (4, 0), (2, 0)],
        7: [(397, 160), (21, 4), (23, 0), (6, 0), (1, 0), (0, 0)],
    }
    for d, counts in expected.items():
        first, nodes = CASES[d]
        require(first + len(counts) == nodes[-1])
        for n, pair in enumerate(counts, first):
            levels = [walsh_sums(p, d) for p in profiles(n, d, 1)]
            kept = [a for a in levels if a[0]**2 + sum(map(abs, a[1:])) <= 4**(d-1)]
            require((len(levels), len(kept)) == pair)
            if (n, d) == (19, 6):
                require(sorted(kept) == [[-6, 0, 114, 0, -418, 0, 342],
                                         [13, 0, 57, 0, -361, 0, 323]])
            print(f"Point-transitive ({n},{d})  {len(levels)} -> {len(kept)} profiles")


def main():
    control()
    require(3**163 < 6**100)
    survivors = []
    for d, (first, nodes) in CASES.items():
        require((d, first) in [(3, 7), (9, 37)] or (first-1)**100 <= d**163)
        require(nodes == sorted(set(nodes)) and len(nodes) == d+1 and nodes[0] == 0)
        bound = sum(max(0, lagrange(nodes, j, 1)) for j in nodes[1:])
        require(bound < 1)
        print(f"d={d}  n>={nodes[-1]} excluded by p(1)<={bound}")
        for n in range(first, nodes[-1]):
            if modular_obstruction(n, d):
                print(f"  n={n}  modular obstruction")
                continue
            ps = list(profiles(n, d))
            norms = [sum(map(abs, walsh_sums(p, d))) for p in ps]
            cap = 4**(d-1)
            print(f"  n={n}  profiles={len(ps)}  Walsh norms={norms}  cap={cap}")
            survivors.extend((n, d, p) for p, norm in zip(ps, norms) if norm <= cap)
    require(len(survivors) == 1)
    n, d, p = survivors[0]
    require((n, d) == (31, 8) and p[3]*comb(n, 3) == 2945 and p[30] == 1)
    print("Only (31,8) remains under pair symmetry. See README for the group argument.")
    point_transitive()


if __name__ == "__main__":
    main()
