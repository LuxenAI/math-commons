"""When the dot must be reached before C. See DOT_REACH.md."""
from math import inf

from mappings import HANZI, SHARED, units
from near_miss import PAGES, catalogue
from optimize import capacity
from pair_l import checked_distances


def pair_test():
    assert SHARED['·'] == b'\xa1\xa4' and '·' not in HANZI
    assert len(units('·').get(20, b'')) != 2
    # In a suffix consisting entirely of two-byte UTF-8 scalars,
    # the physical last word cannot be a base Hanzi pair.
    assert all(x != c.encode() for c, x in HANZI.items())
    prices = {}
    for page in PAGES:
        rules = [(x[::-1], y[0], len(x)-1-h-k)
                 for (x, y), (h, k) in catalogue(page).items()]
        _, pairs = checked_distances(rules)
        price = pairs.get((0xa4, 0xa1, False), inf)
        if price != inf:
            prices[page] = price
    assert prices == {7: 6, 21: 8, 22: 5, 23: 9}
    print('Reverse prices for the untouched dot', prices)


def bounds(m, n, b, s, x, z):
    """Integer limits for a no-join shape, or None for a wider range."""
    total, words = m+2*n+b, m+n+s
    excess = total-words
    margin = 8*total+24*words-x
    if not 0 <= margin < 24:
        return None
    k = margin//3
    d = (z-8*total-32*words+5*excess+4*k)//5
    if d >= 5:
        return None
    # r shared cells after the marked dot. At least one G precedes it.
    end = int(b == 2*s)
    max_t = max(n-1 + (n-r)//2 + (r+s+1-end)//2 + k+d-2*r
                for r in range(n-1))
    return k, d, max_t


def profiles(x, z, y):
    for n in range(2, (y-104)//13+1):
        for m in range(1, (y-104-13*n)//8+1):
            for b in range(2, (y-104-13*n-8*m)//8+1):
                for s in range((b+3)//4, b//2+1):
                    total, words = m+2*n+b, m+n+s
                    excess = total-words
                    assert total < 256 and 8*total+12*words+excess < x
                    margin = 8*total+24*words-x
                    if margin < 0 or 8*total+15*excess-4*(margin%3) < 4*x-3*z:
                        continue
                    yield m, n, b, s


def verify():
    pair_test()
    for level, ceiling in [('L', 681), ('M', 554), ('Q', 460)]:
        x, z = capacity(9, level)+1, capacity(10, level)
        rows = list(profiles(x, z, ceiling))
        excluded = {}
        for row in rows:
            result = bounds(*row, x, z)
            if result is not None and row[2]-row[3] > result[2]:
                excluded[row] = result
        remaining = set(rows)-excluded.keys()
        assert (len(rows), len(excluded), max(p[2] for p in rows), max(p[2] for p in remaining)) == {
            'L': (1803, 8, 32, 32), 'M': (776, 14, 26, 24), 'Q': (1361, 14, 26, 26)}[level]
        print(level, ceiling, 'profiles', len(rows), 'removed', len(excluded),
              'U byte cap', max(p[2] for p in rows), 'to', max(p[2] for p in remaining))
        if level == 'M':
            assert len(rows) == 776 and max(p[2] for p in remaining) == 24
            assert {p: v for p, v in excluded.items() if p[2] > 24} == {
                (27, 2, 26, 13): (2, 2, 12), (28, 2, 25, 12): (2, 2, 12)}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
