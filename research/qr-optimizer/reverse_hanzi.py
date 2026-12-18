"""Version 10 lower bounds for the C, S, G, UTF-8 order.

See REVERSE_HANZI.md. The two reverse queue languages cover both sides
of the Hanzi / UTF-8 boundary, without an assumed sign of the lead.
"""
from math import inf

from hanzi_exit import check_exit
from larger import TMP, tables
from optimize import HEADER, capacity
from pair_l import DOT, catalogue, checked_distances, reverse_seed
from round_price import LEADS, WORDS, passes

LIMIT = 50
CEILINGS = {'L': 686, 'M': 559, 'Q': 482, 'H': 374}


def shared_tail(c):
    """State 1 has seen A4. Read A1 then zero or more reversed S words."""
    if c == 0xa1:
        yield 1, 2
    for i, b in enumerate(LEADS, 3):
        if bytes((b, c)) in WORDS:
            yield 2, i
        if c == b:
            yield i, 2


def arcs(c, wrap):
    """A residual contained in S and G, with an optional partial first cell."""
    assert not wrap
    if 0xa1 <= c <= 0xa4 or 0xb0 <= c <= 0xfa:
        yield 0, 6
        yield 7, 6
    if 0xa1 <= c <= 0xfe:
        yield 0, 7
        yield 6, 7
    if c == 0xa4:
        yield 0, 1
        yield 6, 1
    yield from shared_tail(c)


def overflow(c, wrap=False):
    """Reversed UTF-8 prefix, at least one full Hanzi pair, mark and S tail."""
    assert not wrap
    if 0x80 <= c <= 0xbf:
        yield 0, 8
        yield 11, 8
        yield 8, 9
        yield 9, 10
    if 0xc2 <= c <= 0xf4:
        yield 0, 11
        yield 8, 11
        if c >= 0xe0:
            yield 9, 11
        if c >= 0xf0:
            yield 10, 11
    if 0xa1 <= c <= 0xfe:
        yield 11, 7
        yield 6, 7
    if 0xa1 <= c <= 0xa4 or 0xb0 <= c <= 0xfa:
        yield 7, 6
    if c == 0xa4:
        yield 6, 1
    yield from shared_tail(c)


def weighted_passes(rules, weight, limit):
    """ROUND_PRICE's two-copy recurrence with one additive nonnegative cost.

    All expanded bytes are high. One complete pass rewrites a nonempty
    string, so at most LIMIT-1 passes can follow the terminal rule.
    """
    states = 12
    moves, roots = [], []
    for x, y, d in rules:
        w = weight(x, d)
        assert w >= 0 and min(x) >= 128 and len(y) == 1
        if len(x) > 1 and x.endswith(y):
            assert len(x) == 2
            roots.append((x[0], w))
        moves.append((x, y[0], w))

    def matrix():
        return [{} for _ in range(2*states)]

    def product(a, b):
        out = matrix()
        for row, entry in zip(a, out):
            for j, u in row.items():
                for k, v in b[j].items():
                    if u+v <= limit and u+v < entry.get(k, limit+1):
                        entry[k] = u+v
        return out

    def blank():
        return {b: matrix() for b in range(128, 256)}

    # One optional partial pass. Its unprocessed part ends with a
    # zero-cost jump from the accepting state to the right start.
    layer = blank()
    for c in layer:
        for i, j in overflow(c):
            layer[c][i][j] = 0
            if j == 2:
                layer[c][i][states] = 0
    for x, y, w in moves:
        paths = list(overflow(x[0]))
        for c in x[1:]:
            paths = [(i, j) for a, j in overflow(c) for i, k in paths if k == a]
        for i, j in paths:
            row = layer[y][i+states]
            if w <= limit and w < row.get(j+states, limit+1):
                row[j+states] = w

    best = inf
    for depth in range(LIMIT):
        for root, w in roots:
            for i in range(states):
                best = min(best, w + layer[root][i].get(i+states, inf))
        if depth+1 == LIMIT:
            break
        nxt = blank()
        for x, y, w in moves:
            mat = layer[x[0]]
            for c in x[1:]:
                mat = product(mat, layer[c])
            for left, right in zip(mat, nxt[y]):
                for j, z in left.items():
                    if z+w <= limit and z+w < right.get(j, limit+1):
                        right[j] = z+w
        if nxt == layer:
            break
        layer = nxt
    return best if best <= limit else inf


def profiles(level, ceiling):
    """Width bounds on total d and both overflow costs."""
    x, z = capacity(9, level) + 1, capacity(10, level)
    headers = 4*12 + 2*HEADER[4][0] + 2*HEADER[13][0]
    assert headers == 104
    data = ceiling - headers
    assert 5*data < 2*x  # any implicit base copy would fit below x
    good = {}
    first, second = -1, -1
    for m in range(1, data//8 + 1):
        for n in range(2, (data - 8*m)//13 + 1):
            for b in range(2, (data - 8*m - 13*n)//8 + 1):
                N = 2*n + m + b
                assert N < 256
                for s in range((b+3)//4, b//2 + 1):
                    scalars = m + n + s
                    excess = N - scalars
                    G = 8*N + 24*scalars
                    if G < x:
                        continue
                    d = (8*N + 15*excess - 4*x + 3*z - 4*((G-x) % 3)) // 15
                    if d < 0:
                        continue
                    d = min(d, excess)
                    good[m] = max(good.get(m, 0), d)
                    # Each mandatory four-byte UTF-8 identity reserves
                    # three units of excess and d outside C.
                    reserve = 3*max(0, b-3*s)
                    dc = d - reserve
                    lead = excess - reserve  # upper bound at the end of C
                    if dc < 0 or lead <= 2*n:
                        continue
                    first = max(first, m+2*dc)
                    if lead >= 2*n+2 and m >= 20 and m+2*dc >= 36:
                        native = max(0, 2*n+2-dc)
                        second = max(second, m+15*dc-native)
    return good, first, second


def verify():
    check_exit()
    TMP.mkdir(exist_ok=True)
    path = TMP/'reverse-hanzi-transitions.txt'
    tables(path)
    shared, pages = catalogue(path)
    assert all(x[-1] != 0xa4 for x, y, _ in shared if y == DOT)
    seed = reverse_seed(shared)
    assert seed == (0xa4, 0xa1, False)
    assert LEADS == [0xa1, 0xa3, 0xf5]
    candidates = {}
    for page, row in pages.items():
        rules = [(x[::-1], y, d) for x, y, d in row if min(x) >= 128]
        _, pairs = checked_distances([(x, y[0], d) for x, y, d in rules])
        if seed in pairs:
            candidates[page] = rules
    print('Pages surviving the marked pair', sorted(candidates), flush=True)
    assert set(candidates) == {7, 21, 22, 23}

    def minimum(page, budget):
        return passes(candidates[page], False, LIMIT, budget, edges_for=arcs, states=8)

    lower = {p: minimum(p, None) for p in candidates}
    print('Contained C minima through', LIMIT, lower, flush=True)
    assert lower == {7: inf, 21: 45, 22: inf, 23: 39}

    # A0 is the only starting lead on page 22 and persists through C.
    page22 = candidates[22]
    assert {x[:-1] for x, y, _ in page22 if len(x) > 1 and x.endswith(y)} == {b'\xa0'}
    assert {x for x, y, _ in page22 if y == b'\xa0'} == {b'\xa0', b'\xa0\xc2'}
    assert passes(page22, False, 20, None, edges_for=overflow, states=12) == 20
    w1 = {p: weighted_passes(rules, lambda x, d: 1+2*d, 52)
          for p, rules in candidates.items()}
    w2 = weighted_passes(page22, lambda x, d: 1+15*d-(len(x)-1-d), 116)
    print('Overflow minima through 52', w1, 'and page 22 through 116', w2, flush=True)
    assert w1 == {7: 52, 21: inf, 22: 36, 23: inf} and w2 == 116

    budgets = {}
    expected = {'L': (48, 51, 113), 'M': (40, 41, 96),
                'Q': (32, 39, -1), 'H': (28, 40, -1)}
    for level, ceiling in CEILINGS.items():
        good, first, second = profiles(level, ceiling)
        print(level, 'through', ceiling, 'maximum m, W1, W2',
              max(good), first, second, flush=True)
        assert (max(good), first, second) == expected[level]
        assert max(good) <= LIMIT and first < 52 and second < w2
        for p, need in lower.items():
            possible = [d for m, d in good.items() if m >= need]
            if possible:
                budgets[level, p] = max(possible)
    assert budgets == {('L', 21): 2, ('L', 23): 6, ('M', 23): 0}
    for p in {p for _, p in budgets}:
        budget = max(d for (_, page), d in budgets.items() if p == page)
        value = minimum(p, budget)
        print('Contained page', p, 'through d', budget, 'minimum C', value, flush=True)
        assert value == inf


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
