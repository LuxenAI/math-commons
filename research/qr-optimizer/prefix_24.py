"""Minimum after fixing 24 scalars and 48 bytes of the 681-bit input."""
from collections import Counter
from math import inf

from cuts import factors, packing
from emit import stream
from near_miss import PAGES, catalogue, maximum
from optimize import capacity, solve
from pair_l import checked_distances
from prefix_26 import entrances, exact, native_alignment, prefix, shift_jis
from v10_681 import HEAD, PREFIX, QUEUE


def contacts(start, room, need):
    candidates = entrances(start, room, need)
    assert Counter(h+g for q, b, h, g, data in candidates) == {
        0: 1, 1: 7, 2: 52, 3: 97, 4: 21, 5: 73, 6: 131, 7: 435, 8: 856}
    assert min(len(q) for q, *_ in candidates) == 8
    tried, hits = Counter(), []
    for p in PAGES:
        rules = [(x, y, 1) for x, y in catalogue(p)]
        _, pairs = checked_distances([(x, y[0], 1) for x, y, _ in rules])
        for q, left, h, g, data in candidates:
            limit = left//8
            if pairs.get((q[-1], q[0], True), inf) > limit:
                continue
            if any(pairs.get((a, b, False), inf) > limit for a, b in zip(q, q[1:])):
                continue
            tried[p] += 1
            n = exact(q, limit, rules)
            if n != inf:
                assert p == 22
                hits.append((q, left, n, data))
    assert tried == {4: 15, 7: 870, 21: 207, 22: 1661, 23: 8, 24: 22}
    assert len(hits) == 24
    print(len(candidates), 'entrances,', sum(tried.values()), 'ordered tests,',
          len(hits), 'contacts on page 22', flush=True)
    return hits


def prefix_prices(data, q):
    text = PREFIX[:24]+data.decode('gb2312')
    raw = HEAD[:48]+data
    assert raw.endswith(q)
    consumed = raw[:-len(q)]
    [(guess, path)] = factors(text, consumed, False)
    assert not guess and path[0] == (b'\xd8', {(24, 4)})
    z = packing(path, 0, 1)['bits']
    plan = solve(text, consumed, 0, False)
    e, mode, word = plan.segments[-1]
    assert mode in (4, 13)
    # Force the last segment to Byte under each possible final assignment.
    # If there is a choice, the final segment has exactly one word.
    labels = path[-1][1]
    pages = {p for p, m in labels if p}
    assert len(pages) == 1 or word == path[-1][0]
    costs = []
    for p in pages:
        assert (p, 4) in labels and (e == p or word == path[-1][0])
        costs.append(len(stream(9, plan.segments[:-1] + ((p, 4, word),))))
    return plan.bits, max(costs), z


def frontier(q, left, n, data, rules):
    x, byte, z = prefix_prices(data, q)
    score = maximum({key: (5*h+9*k,) for key, (h, k) in rules.items()}, 0, q)
    assert score >= 0
    for m in range(n, left//8+1):
        for a in range((left-8*m)//3+1):
            numeric = (10*a+2)//3
            if 8*m+min(8*a, 14+numeric) > left:
                continue
            body = 8*(len(q)+m)
            for r in range(m+1):
                upper = body+8*a+min(x+24*m, byte+24*r)
                need = z+body+32*r+min(8*a, 15+numeric)-capacity(10, 'L')
                if upper > capacity(9, 'L') and need <= score:
                    yield q, m, a, r, upper, need


def verify():
    assert (capacity(9, 'L'), capacity(10, 'L')) == (1856, 2192)
    q0 = HEAD[40:48]
    assert q0.hex() == 'ecbaa1eda1aeb1a1'
    prefix(PREFIX[:24], HEAD[:48], 40, 846)
    room, need = 680-395-24, 1857-846-8*len(q0)
    assert (room, need) == (261, 947)
    native_alignment(q0, 680, need, implicit=343)
    shift_jis(q0, 680, room, need)
    rules = catalogue(22)
    hits = contacts(q0, room, need)
    rows = [r for hit in hits for r in frontier(*hit, rules)]
    print(len(rows), "rows need ordered savings tests", flush=True)
    assert [(q.hex(), m, a, r, x, s) for q, m, a, r, x, s in rows] == [
        ('eda1aeb1a1ecbaa1ae', 27, 1, 27, 1862, 27),
        ('eda1aeb1a1ecbaa1ae', 28, 0, 27, 1862, 27),
        ('aeb1a1ecbaa1aeeda1', 26, 0, 26, 1862, 22)]
    moves = [(x, y, 9*(len(x)-1)-5*h-9*k) for (x, y), (h, k) in rules.items()]
    assert min(d for _, _, d in moves) >= 0
    for q, m, a, r, x, saving in rows:
        assert exact(q, m, moves, 9*len(q)-saving) == inf
        print(q.hex(), 'needs', saving, 'bits saved within', m, 'words, excluded')
    assert (QUEUE, 183, 21, HEAD[48:]) in hits
    # The example needs 184 bits at this cut. The relaxed prices must admit it.
    assert any(m == 23 and a == 0 for q, m, a, *_ in
               frontier(QUEUE, 184, 21, HEAD[48:], rules))
    print('10-L, first 24 scalars and 48 bytes fixed, minimum 681')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
