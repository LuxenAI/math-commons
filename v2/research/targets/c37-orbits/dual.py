"""Exact weight-enumerator replay. Python 3.9+, no solver or run artifacts."""
from bisect import bisect_left, bisect_right
from math import comb, gcd, lcm, prod

# Same target intervals as the main proof. Include x=1 in each moment test.
# The first integer is the first dimension tested, followed by the test nodes.
CASES = {
    2: (4, (0, 1, 2, 4)),
    3: (7, (0, 1, 2, 5, 7)),
    4: (10, (0, 1, 2, 5, 9, 11)),
    5: (14, (0, 1, 2, 6, 10, 14, 16)),
    6: (19, (0, 1, 2, 6, 11, 16, 20, 22)),
    7: (24, (0, 1, 2, 6, 12, 18, 24, 28, 30)),
    8: (30, (0, 1, 2, 6, 12, 20, 27, 33, 37, 39)),
    9: (37, (0, 1, 2, 6, 12, 20, 28, 36, 42, 46, 48)),
}


def require(ok):
    if not ok:
        raise ValueError('weight-enumerator replay failed')


def check_tail(d, nodes):
    # An integer linear combination that kills every polynomial of degree <= d.
    require(len(nodes) == d + 2 and nodes[:2] == (0, 1) and tuple(sorted(set(nodes))) == nodes)
    den = [prod(x - y for y in nodes if x != y) for x in nodes]
    weights = [lcm(*den) // v for v in den]
    if weights[1] < 0:
        weights = [-w for w in weights]
    for j in range(d + 1):
        require(sum(w * x**j for w, x in zip(weights, nodes)) == 0)
    require(weights[1] + sum(min(0, w) for w in weights[2:]) > 0)


def unit(n, k, pairs):
    # Each point and each pair lies in an integral number of accepted k-sets.
    step = n // gcd(n, k)
    total = n * (n - 1)
    return lcm(step, total // gcd(total, k * (k - 1))) if pairs else step


def half(n, d, length, reverse, pairs):
    """Recover low or high quotient coefficients from one end of the enumerator."""
    def visit(prefix):
        k = len(prefix)
        if k == length:
            yield prefix
            return
        offset = sum(a * comb(n - d, k - j) for j, a in enumerate(prefix))
        step = unit(n, k, pairs)
        layers = range(0, comb(n, k) + 1, step)
        if not reverse and k < 2:
            layers = (0,) if k == 0 else (n,)
        size = comb(d, k)
        for count in layers:
            a = count - offset
            if abs(size - 2*a) <= size * 2**(d - 1):
                yield from visit(prefix + (a,))

    yield from visit(())


def walsh(r):
    """Recover level sums by the binary Krawtchouk transform in dimension d."""
    d = len(r) - 1
    for j in range(d + 1):
        twice = 0
        for k, a in enumerate(r):
            coeff = sum((-1)**i * comb(k, i) * comb(d - k, j - i) for i in range(j + 1))
            twice += (comb(d, k) - 2*a) * coeff
        require(twice % 2 == 0)
        yield twice // 2


def survivors(n, d, pairs=True):
    # Match halves on 0 <= R(1) <= 2^d. Reversal also reverses the product.
    m = (d + 2) // 2
    right = sorted((sum(t), t[::-1]) for t in half(n, d, d + 1 - m, True, pairs))
    sums = [total for total, _ in right]
    rows = [(comb(n, k), unit(n, k, pairs), tuple(comb(n - d, k - j) if k >= j else 0
                                          for j in range(d + 1))) for k in range(n + 1)]
    # Try a central row first for pruning, then check every layer.
    order = [n // 2] + [k for k in range(n + 1) if k != n // 2]
    for left in half(n, d, m, False, pairs):
        start = -sum(left)
        for i in range(bisect_left(sums, start), bisect_right(sums, start + 2**d)):
            r = left + right[i][1]
            counts = [0] * (n + 1)
            for k in order:
                top, step, row = rows[k]
                count = sum(a*b for a, b in zip(r, row))
                if count < 0 or count > top or count % step:
                    break
                counts[k] = count
            else:
                w = tuple(walsh(r))
                if sum(map(abs, w)) <= 4**(d - 1):
                    yield r, w, counts


def energy_minimum(total, size):
    q, r = divmod(abs(total), size)
    return size*q*q + (2*q + 1)*r


def point_transitive():
    # Sharpen the bound at every level, including the singleton constant level.
    expected = {4: [0], 5: [0, 0], 6: [2, 0, 0], 7: [132, 4, 0, 0, 0, 0]}
    for d, counts in expected.items():
        start, nodes = CASES[d]
        kept = []
        for n in range(start, nodes[-1]):
            ws = [w for _, w, _ in survivors(n, d, pairs=False)]
            constant = [w for w in ws if w[0]**2 + sum(map(abs, w[1:])) <= 4**(d-1)]
            levels = [w for w in constant if sum(energy_minimum(a, comb(n, j))
                                                 for j, a in enumerate(w)) <= 4**(d-1)]
            if (n, d) == (24, 7):
                require(len(constant) == 160)
            kept.append(len(levels))
        require(kept == counts)
        print(f'Point symmetry, d={d}, n from {start} through {nodes[-1]-1}: {kept}')


def main():
    control = list(survivors(6, 3))
    require(len(control) == 1 and control[0][1] == (0, -6, 0, 10))
    require(3**163 < 6**100 and set(CASES) == set(range(2, 10)))
    found = []
    for d, (first, nodes) in CASES.items():
        require((first - 1)**100 <= d**163 or (d, first) in {(3, 7), (9, 37)})
        check_tail(d, nodes)
        for n in range(first, nodes[-1]):
            for r, w, counts in survivors(n, d):
                found.append((n, d, counts[3], counts[n - 1]))
                print(f'n={n}, d={d}, quotient={r}, Walsh sums={w}')
    require(found == [(31, 8, 2945, 31)])
    print('All tails passed. Only (31,8) survives pair symmetry, with 2945 triples and all 31 sets of size 30.')
    point_transitive()


if __name__ == '__main__':
    main()
