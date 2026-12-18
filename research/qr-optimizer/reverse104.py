"""Classify reverse 104-bit exits using short physical prefixes."""
from collections import Counter, defaultdict
from heapq import heappop, heappush
from pathlib import Path
from tempfile import TemporaryDirectory

from hanzi_swap import example
from larger import tables
from optimize import certify
from projection import floor
from short_labels import check

K, B, H = (20, 8), (20, 4), (29, 13)
DOT = b'\xa1\xa4'


def read_table(file):
    # Index by the first physical byte consumed from the pending lead.
    rules = defaultdict(lambda: defaultdict(set))
    ends = defaultdict(set)
    for line in file.read_text().splitlines():
        raw, new, a, m, mask, _ = line.split()
        label = int(a), int(m)
        x, y = bytes.fromhex(raw), bytes.fromhex(new)
        if label in (K, B):
            # No physical prefix on 20 can let the expanded spelling
            # get ahead before the terminal. Every omitted word is ASCII.
            assert len(y) <= len(x) or not y.startswith(x)
            assert len(x) <= len(y) or len(x) == 3
        if label == H:
            assert len(y) == 2
        if label in (K, B, H) and len(x) > len(y) and x.startswith(y):
            ends[label].add((x.hex(), y.hex(), int(mask)))
        rules[label][y[0]].add((x, y))
    assert ends == {K: {('e9acaf', 'e9ac', 1 << 26)}, B: {('e9acaf', 'e9ac', 1 << 26)},
                    H: {('e7bc82', 'e7bc', 1 << 26)}}
    print('Aligned terminal leads on 20 and 29 are AF and 82, each costing two')
    return rules


def moves(index, q):
    if q[0] < 128:
        yield q[1:]+q[:1], 0
    for x, y in index[q[0]]:
        z = q+x
        if len(z) > len(y) and z.startswith(y):
            yield z[len(y):], 2*int(len(x) == 3)


def closure(index, seeds):
    todo = set(seeds)
    seen = set()
    while todo:
        q = todo.pop()
        if q not in seen:
            seen.add(q)
            assert len(seen) <= 6 and DOT not in q
            todo.update(r for r, _ in moves(index, q))
    return seen


def small_cases(rules):
    for label in (B, K):
        start = closure(rules[label], {b'\xaf'})
        assert start == ({b'\xaf', b'\xef\xbd\xaf'} if label == B else {b'\xaf'})
        leads = closure(rules[H], start)
        assert len(leads) == (4 if label == B else 1)
        print('AF through', label, 'then ordinary Hanzi', sorted(q.hex() for q in leads))
    for label in (K, (28, 4), (26, 4)):
        leads = closure(rules[label], {b'\x82'})
        assert len(leads) == (6 if label == K else 1)
        print('82 through', label, sorted(q.hex() for q in leads))


def mixed(index):
    # Include the terminal cost and relax all other costs except
    # three-byte strict words. Check the resulting distances locally.
    start = b'\x82'
    todo = [(2, start)]
    dist = {}
    while todo:
        value, q = heappop(todo)
        if q in dist:
            continue
        assert DOT not in q
        dist[q] = value
        for r, cost in moves(index, q):
            if value+cost < 20 and r not in dist:
                heappush(todo, (value+cost, r))
    assert dist[start] == 2
    for q, value in dist.items():
        for r, cost in moves(index, q):
            assert dist.get(r, 20) <= value+cost
    counts = Counter(dist.values())
    assert counts == dict(zip(range(2, 20, 2), (2, 8, 14, 33, 71, 199, 669, 2952, 15290), strict=True))
    print('82 through Shift JIS Byte, no A1 A4 in', len(dist), 'states', sorted(counts.items()))


def verify():
    with TemporaryDirectory() as tmp:
        file = Path(tmp)/'rules'
        tables(file)
        check(file, True)
        rules = read_table(file)
    small_cases(rules)
    mixed(rules[B])
    # The C G S U order is excluded by a separate price bound.
    # At the Q endpoint it must remain available.
    text, raw = example('Q')
    v, plan, _ = certify(text, raw, 'Q')
    assert v == 5 and floor(text, raw, 0) == plan.bits == 460
    assert [(a, m) for a, m, _ in plan.segments] == [(15, 4), H, (30, 13), (26, 4)]
    v, strict, _ = certify(text, raw, 'Q', False)
    assert (v, strict.bits) == (10, 1230)
    print('Endpoint retained, 1230 to 460 bits at Q, both readers')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
