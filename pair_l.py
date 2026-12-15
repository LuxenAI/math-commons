"""Two marked bytes after an ECI 30 dot. Part of the version 10-L proof.

Run python3 -B pair_l.py. The result applies when the shared Hanzi segment
S is followed only by a final single-byte page C. The pending bytes must
remain positive until they align. If only singletons remain in the whole
message, a negative lag cannot recover, so that alignment is necessary.

The lower bound charges 128*d for the rest of S and 128*d+1 per non-ASCII
C word. Here d is base excess outside potentially native-eligible cells.
For applications here C has at most 80 words, so taking the quotient
and remainder modulo 128 recovers the d and count components of a cost.
No priority, sharpness or feasibility of a relaxed path is assumed.
"""
from collections import defaultdict
from heapq import heappop, heappush
from math import inf
from typing import NamedTuple

from larger import TMP, tables
from mappings import CODECS, HANZI, SHARED, SINGLE, decode1, units

PAGES = (3, *sorted(SINGLE))
WEIGHT = 128
DOT = bytes.fromhex('a1a4')
# Keys are (byte immediately preceding A4 in the circular queue, wraps).
# A wrap means A4 is first in the linear queue and its predecessor is last.
SEEDS = ((0xA1, False), (0xA1, True), (0xAE, True), (0xB1, True), (0xC1, True))


class Rule(NamedTuple):
    x: bytes
    y: bytes
    d: int


def catalogue(path):
    """Check the forward word choices, including their aligned terminal forms."""
    shared = set()
    pages = {e: set() for e in PAGES}
    with path.open() as rows:
        for line in rows:
            old, new, page, mode, mask, hit = line.split()
            page, mode, mask, hit = map(int, (page, mode, mask, hit))
            if page != 30 and page not in pages:
                continue
            x, y = bytes.fromhex(old), bytes.fromhex(new)
            c = y.decode('euc_kr' if page == 30 else CODECS[page])
            assert len(c) == 1 and not c.isascii() and 1 <= len(x) <= 3
            assert mask == sum(1 << e for e, data in units(c).items() if data == x) > 0
            native = len(x) == 2 and (units(c).get(20) == x or HANZI.get(c) == x)
            rule = Rule(x, y, len(x) - 1 - int(native))
            if page == 30:
                assert mode == 13 and len(y) == 2 and SHARED[c] == y
                assert bool(hit) == (y == DOT)
                shared.add(rule)
            else:
                # ASCII rotations may pass unmarked bytes for free. Neither
                # marked byte nor a later descendant of one can be ASCII.
                assert mode == 4 and len(y) == 1 and y[0] >= 128 and not hit
                pages[page].add(rule)
    # Check completeness independently by traversing the two kinds of
    # expanded cells and every reverse-compatible base word they offer.
    assert {(r.x, r.y) for r in shared} == {
        (x, y) for c, y in SHARED.items() for x in units(c).values()
    }
    for e, rules in pages.items():
        expected = set()
        for b in range(128, 256):
            y = bytes([b])
            if c := decode1(y, CODECS[e]):
                assert units(c)[e] == y
                expected.update((x, y) for x in units(c).values())
        assert expected and {(r.x, r.y) for r in rules} == expected
    return sorted(shared), {e: sorted(rules) for e, rules in pages.items()}


def predecessors(shared):
    """Minimum d already paid in S to reach each possible pair at entry to C."""
    # At the dot, x cannot consume the first byte of its own y or end
    # the interval. Thus both A1 and A4 are left at the back of the queue.
    dots = [x for x, y, _ in shared if y == DOT]
    assert dots and all(len(x) <= 2 and x[-1:] != DOT[:1] for x in dots)
    # While A1 remains in front of A4, no S rule can swallow both.
    # Once A1 is removed, A4 is at the front and no S rule can start.
    assert all(DOT not in x and x[0] != 0xA4 for x, _, _ in shared)
    assert all(b >= 128 for _, y, _ in shared for b in y)
    fees = {(0xA1, False): 0}
    for x, y, d in shared:
        if x[-1] == 0xA1:
            key = y[-1], True
            fees[key] = min(fees.get(key, inf), d)
    assert set(fees) == set(SEEDS)
    assert [fees[s] for s in SEEDS] == [0, 0, 0, 0, 2]
    return fees


def reverse_seed(shared):
    # In reverse the dot leaves A4 A1 in the queue. The only reversed
    # S word containing A4 starts with A4 BC, which cannot use this pair.
    # Thus both bytes survive in their original linear orientation.
    assert all(x[::-1][-1:] != DOT[::-1][:1] and len(x) <= 2
               for x, y, _ in shared if y == DOT)
    assert {x[::-1] for x, _, _ in shared if 0xA4 in x} == {bytes.fromhex('a4bcef')}
    return 0xA4, 0xA1, False


def distances(rules, seeds):
    """Lower costs for queues containing one marked byte or a marked pair.

    Interior C moves match q+y=x+r with one-byte y and nonempty r.
    Thus x is a prefix of q. An affected mark is passed to the new y.
    Steps touching neither mark are free in this relaxation.
    """
    costs = [(x, y[0], WEIGHT*d + 1) for x, y, d in rules]
    _,pair = checked_distances(costs)
    return tuple(pair.get(seed, inf) for seed in seeds)


def checked_distances(costs, targets=None):
    """Distances and local inequalities for any nonnegative edge costs."""
    assert all(cost >= 0 for _, _, cost in costs)
    single = [inf] * 256
    terminal_pairs = []
    if targets is not None:
        for q, cost in targets.items():
            assert q and cost >= 0
            for a in q:
                single[a] = min(single[a], cost)
    by_first = defaultdict(list)
    by_last = defaultdict(list)
    for x, y, cost in costs:
        if targets is None and len(x) > 1 and x[-1] == y:
            # Alignment is x = q + y. The positive queue has length 1 or 2.
            for a in x[:-1]:
                single[a] = min(single[a], cost)
            if len(x) == 3:
                terminal_pairs.append((x[0], x[1], cost))
        by_first[y].append((x[0], cost))
        by_last[y].append((x[-1], cost))

    # Nonnegative edge costs. A shortest simple path uses at most 255 arcs.
    for _ in range(256):
        prior = single.copy()
        for x, y, cost in costs:
            for a in x:
                single[a] = min(single[a], cost + prior[y])
        if single == prior:
            break
    assert single == prior

    pair = {}
    queue = []

    def offer(i, j, wrap, value):
        key = i, j, wrap
        if value < pair.get(key, inf):
            pair[key] = value
            heappush(queue, (value, key))

    if targets is not None:
        for q, cost in targets.items():
            for i, j in zip(q, q[1:]):
                offer(i, j, False, cost)
            if len(q) > 1:
                offer(q[-1], q[0], True, cost)
    for i, j, cost in terminal_pairs:
        offer(i, j, False, cost)
        offer(j, i, True, cost)
    for x, y, cost in costs:
        if len(x) >= 2:
            # Consuming both marks inside x merges them. For a wrap, x
            # must then be the whole queue with first j and last i.
            for i, j in zip(x, x[1:]):
                offer(i, j, False, cost + single[y])
            offer(x[-1], x[0], True, cost + single[y])

    while queue:
        value, key = heappop(queue)
        if pair[key] != value:
            continue
        i, j, wrap = key
        if wrap:
            # The old interior pair lost its first mark at the end of x.
            for a, cost in by_last[i]:
                offer(a, j, False, cost + value)
        else:
            # The old wrapped pair lost its second mark at the start of x.
            for b, cost in by_first[j]:
                offer(i, b, True, cost + value)

    # Independently check every local inequality used for the induction.
    def dist(i, j, wrap):
        return pair.get((i, j, wrap), inf)

    for x, y, cost in costs:
        if targets is None and len(x) > 1 and x[-1] == y:
            assert all(single[a] <= cost for a in x[:-1])
            if len(x) == 3:
                assert dist(x[0], x[1], False) <= cost
                assert dist(x[1], x[0], True) <= cost
        assert all(single[a] <= cost + single[y] for a in x)
        if len(x) >= 2:
            for i, j in zip(x, x[1:]):
                assert dist(i, j, False) <= cost + single[y]
            assert dist(x[-1], x[0], True) <= cost + single[y]
        for a in range(256):
            assert dist(x[-1], a, False) <= cost + dist(y, a, True)
            assert dist(a, x[0], True) <= cost + dist(a, y, False)
    if targets is not None:
        for q, cost in targets.items():
            assert all(single[b] <= cost for b in q)
            assert all(dist(i, j, False) <= cost for i, j in zip(q, q[1:]))
            assert len(q) == 1 or dist(q[-1], q[0], True) <= cost
    return single, pair


def require_single_page():
    """Rule out a J=76 ending with no declared single-byte page.

    Assume the three openings from NARROW_L.md, with the first requesting
    multibyte Byte words. The only other source of non-ASCII singletons
    would be one Shift JIS Byte segment. At most d/2 changed kana are
    possible. Unchanged ones number at most the changed ones plus t+u+1.
    Thus b<=2t+d+u+1 implies n<=3r+d+1 for r=t+u+a and n=b+t+a.
    Maximize r and d using the same necessary inequalities as header76.
    """
    for h in range(1, (640-76)//13+1):
        for n in range(1, (640-76-13*h)//8+1):
            r = (32*n+40*h-1864)//24
            d = min(h+r, (8*n+31*h+15*r-852)//15)
            assert min(r, d) < 0 or n > 3*r+d+1


def header76(d, minimum, maximum):
    """Consequences at J=76, after proving the three required openings.

    For Y<=640 take h native cells and n Byte data bytes, including ASCII.
    Put r=t+u+a. Then G=32n+40h-24r>=1864 and
    852<=4X-3Z<=8n+31h+15(t-d)+5a<=8n+31h+15(r-d).
    Maximizing n and r only relaxes these two tests.
    """
    bounds = []
    for h in range(1, (640-76)//13+1):
        n = (640-76-13*h)//8
        r = (32*n+40*h-1864)//24
        if r >= 0 and 8*n+31*h+15*(r-d) >= 852:
            bounds.append((h, r))
    assert min(h for h, _ in bounds) == minimum
    assert max(r for _, r in bounds) == maximum
    print('J=76 with d >=', d, 'requires h >=', minimum, 'and t+u+a <=', maximum)


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP / 'pair-transitions.txt'
    tables(path)
    shared, pages = catalogue(path)
    fees = predecessors(shared)
    forward = [(i, 0xA4, wrap) for i, wrap in SEEDS]
    backward = [reverse_seed(shared)]
    expected = {
        7: ((5, 8), (5, 9), (5, 25), (4, 15), (4, 17)),
        21: ((8, 17), (8, 18), (9, 16), (7, 12), None),
        22: ((3, 10), (3, 11), (3, 13), (2, 36), (2, 34)),
        23: ((9, 11), (9, 12), None, (9, 16), None),
    }
    rev_expected = {7: (6, 11), 21: (8, 18), 22: (5, 8), 23: (9, 11)}
    best = rev_best = inf
    for page, rules in pages.items():
        scores = distances(rules, forward)
        row = tuple(None if s == inf else divmod(s, WEIGHT) for s in scores)
        assert row == expected.get(page, (None,) * len(SEEDS))
        # d always refers to the original byte order, even when reading
        # backward. Reversing x must not change its native eligibility.
        reversed_rules = [Rule(r.x[::-1], r.y[::-1], r.d) for r in rules]
        rev, = distances(reversed_rules, backward)
        rev_row = None if rev == inf else divmod(rev, WEIGHT)
        assert rev_row == rev_expected.get(page)
        rev_best = min(rev_best, rev)
        if page in expected:
            print('Final page', page, 'forward C costs (d, words)', *row, 'reverse', rev_row)
        price = min(v + WEIGHT*fees[key] for v, key in zip(scores, SEEDS))
        assert price >= (2*WEIGHT + 36 if page == 22 else 4*WEIGHT)
        best = min(best, price)
    assert best == 2*WEIGHT + 36
    # In particular, for fewer than 36 remaining non-ASCII C words, d>=3.
    assert rev_best == 5*WEIGHT + 8
    print('Checked', len(PAGES), 'pages. Minimum 128d + C words in the relaxation',
          best, 'forward and', rev_best, 'reverse.')
    require_single_page()
    header76(2, 10, 11)
    header76(5, 12, 10)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
