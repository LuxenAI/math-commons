"""Reproduce the pressure counts in ENDPOINTS.md through 1,862 total slack."""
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
    ('Q', 445, 32083, 1688, 924, 842, 3981, 201),
    ('M', 546, 30162, 1666, 902, 645, 3027, 441),
    ('L', 658, 25476, 1618, 854, 716, 2334, 410),
    ('Q', 446, 38196, 1738, 974, 1435, 4672, 191),
    ('M', 547, 36146, 1716, 952, 1215, 3729, 502),
    ('L', 659, 30721, 1668, 904, 1217, 2878, 513),
    ('L', 660, 36122, 1718, 954, 2109, 3305, 603),
    ('Q', 447, 45138, 1788, 1024, 2413, 5582, 240),
    ('M', 548, 41765, 1766, 1002, 2094, 4214, 580),
    ('M', 549, 49762, 1816, 1052, 3244, 5025, 642),
    ('L', 661, 43169, 1768, 1004, 3289, 3929, 618),
    ('Q', 448, 52282, 1838, 1074, 3863, 6323, 266),
    ('L', 662, 51807, 1818, 1054, 4968, 4723, 757),
)


def verify():
    assert (3, 6, 1, 56, 1638) in ascii_parts(444, 1638)
    wider = {('Q',444):(57,25,0), ('M',545):(22,9,0), ('L',657):(0,2,0),
             ('Q',445):(119,87,4), ('M',546):(102,66,8), ('L',658):(26,29,0),
             ('Q',446):(199,181,24), ('M',547):(206,132,15), ('L',659):(109,80,3),
             ('L',660):(156,134,8), ('Q',447):(310,346,28), ('M',548):(251,248,32),
             ('M',549):(389,451,62), ('L',661):(258,260,30), ('L',662):(415,430,29),
             ('Q',448):(413,527,53)}
    for level, y, *expected in CHECKS:
        rows = list(arithmetic(level, y, endpoints=True))
        gb, patterns = cases(level, y)
        peaks = Counter()
        collapsed = lost32 = lost36 = 0
        for j, h, t, u, d, b, g, s, a, mode in rows:
            if s >= 1584:
                peaks[j] += 1
            assert s < 1848 and (not mode or s<1200)
            lost32 += s>=1648 and j>=108 and h>2
            lost36 += s>=1800 and j>=112
            collapsed += bool(mode and s>=800 and j>=92)
        assert lost36 == {('L',662):4,('Q',448):5}.get((level,y),0)
        if (level,y) in wider:
            assert (sum(peaks.values()),collapsed,lost32) == wider[level,y], (level,y,lost32)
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
