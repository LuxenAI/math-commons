"""Version 10 obstruction for a reverse residual contained in Hanzi.

See REVERSE_HANZI.md for the order of assignments and the two lag tests.
"""
from math import inf

from larger import TMP, tables
from optimize import HEADER, capacity
from pair_l import catalogue, checked_distances, reverse_seed
from round_price import LEADS, WORDS, passes

LIMIT = 50
CEILINGS = {'Q': 462, 'M': 553, 'L': 686}


def arcs(c, wrap):
    """Relaxed reverse Hanzi prefix, intact A4 A1, then reversed shared cells."""
    assert not wrap
    lead = 0xa1 <= c <= 0xa4 or 0xb0 <= c <= 0xfa
    if lead:
        yield 0, 6  # optional incomplete cell at the far end of the residual
        yield 7, 6
    if 0xa1 <= c <= 0xfe:
        yield 0, 7
        yield 6, 7
    if c == 0xa4:
        yield 0, 1
        yield 6, 1
    if c == 0xa1:
        yield 1, 2
    for i, b in enumerate(LEADS, 3):
        if bytes((b, c)) in WORDS:
            yield 2, i
        if c == b:
            yield i, 2


def profiles(level, ceiling):
    """Maximum total non-native excess for each singleton count."""
    x, z = capacity(9, level) + 1, capacity(10, level)
    headers = 4*12 + 2*HEADER[4][0] + 2*HEADER[13][0]
    assert headers == 104
    data = ceiling - headers
    assert 5*data < 2*x  # implicit base copy would fit below x
    good = {}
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
                    if d >= 0:
                        good[m] = max(good.get(m, 0), min(excess, d))
    return good


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'reverse-hanzi-transitions.txt'
    tables(path)
    shared, pages = catalogue(path)
    seed = reverse_seed(shared)
    assert seed == (0xa4, 0xa1, False)
    assert LEADS == [0xa1, 0xa3, 0xf5]
    candidates = {}
    for page, row in pages.items():
        rules = [(x[::-1], y, d) for x, y, d in row]
        _, pairs = checked_distances([(x, y[0], d) for x, y, d in rules])
        if seed in pairs:
            candidates[page] = rules
    print('Pages surviving the marked pair', sorted(candidates), flush=True)
    assert set(candidates) == {7, 21, 22, 23}

    def minimum(page, budget):
        return passes(candidates[page], False, LIMIT, budget, edges_for=arcs, states=8)

    lower = {p: minimum(p, None) for p in candidates}
    print('Residual C minima through', LIMIT, lower, flush=True)
    assert lower == {7: inf, 21: 45, 22: inf, 23: 39}

    budgets = {}
    for level, ceiling in CEILINGS.items():
        good = profiles(level, ceiling)
        print(level, 'through', ceiling, 'maximum C length', max(good), flush=True)
        assert max(good) == {'Q': 28, 'M': 38, 'L': 48}[level] <= LIMIT
        for p, need in lower.items():
            possible = [d for m, d in good.items() if m >= need]
            if possible:
                budgets[level, p] = max(possible)
    assert budgets == {('L', 21): 2, ('L', 23): 6}
    for (level, page), budget in budgets.items():
        value = minimum(page, budget)
        print(level, 'page', page, 'through d', budget, 'minimum C', value, flush=True)
        assert value == inf


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
