"""Reproduce the pressure counts in ENDPOINTS.md through 1,662 spare points."""
from collections import Counter

from expanded_prices import arithmetic, ascii_parts, cases

# level, price, profiles, largest s, largest neutral s, pairs, patterns, GB tests
CHECKS = (
    ('L', 655, 14695, 1468, 704, 56, 1399, 255),
    ('M', 543, 18059, 1516, 752, 32, 1816, 281),
    ('Q', 443, 23067, 1588, 824, 141, 2915, 127),
    ('M', 544, 21795, 1566, 802, 132, 2237, 354),
    ('L', 656, 17910, 1518, 754, 128, 1735, 331),
    ('Q', 444, 27322, 1638, 874, 369, 3509, 166),
    ('M', 545, 25362, 1616, 852, 318, 2514, 397),
    ('L', 657, 21132, 1568, 804, 336, 1930, 415),
)


def verify():
    assert (3, 6, 1, 56, 1638) in ascii_parts(444, 1638)
    wider = {('Q',444):(57,25), ('M',545):(22,9), ('L',657):(0,2)}
    for level, y, *expected in CHECKS:
        rows = list(arithmetic(level, y, endpoints=True))
        gb, patterns = cases(level, y)
        peaks = Counter()
        collapsed = 0
        for j, h, t, u, d, b, g, s, a, mode in rows:
            if s >= 1584:
                peaks[j] += 1
            assert s < 1648 and (not mode or s<1200)
            collapsed += bool(mode and s>=800 and j>=92)
        if (level,y) in wider:
            assert (sum(peaks.values()),collapsed) == wider[level,y]
        else:
            assert not collapsed and max(r[7] for r in rows) < 1600
            assert peaks == ({84: 7, 96: 3} if level == 'Q' else {})
        measured = [len(rows), max(r[7] for r in rows), max(r[7] for r in rows if r[9]),
                    sum(r[9] == 3 for r in rows), len(patterns), len(gb)]
        print(level, y, measured, flush=True)
        assert measured == expected


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
