"""An ordered prefix and a cyclic reduction for H/G, S, C. See CYCLIC_G.md."""
from collections import defaultdict
from functools import cache
from math import inf

from larger import TMP, tables
from pair_l import catalogue, checked_distances, predecessors


def cyclic(rules):
    """Can some rotation reduce to a terminal letter using at most three d?"""
    roots = set()
    single = {a: {a} for a in range(128, 256)}
    pair, triple = defaultdict(set), defaultdict(set)
    for x, y, d in rules:
        if min(x) < 128:
            continue
        if len(x) > 1 and x.endswith(y):
            assert len(x) == 2 and d == 1
            roots.add(x[0])
        if len(x) == 1:
            assert d == 0
            single[x[0]].add(y[0])
        elif len(x) == 2:
            pair[tuple(x)].add((y[0], d))
        else:
            assert len(x) == 3 and d == 2
            triple[tuple(x)].add((y[0], d))
    for k in single:
        for group in single.values():
            if k in group:
                group.update(single[k])

    @cache
    def sub(w):
        if len(w) == 1:
            return {u: 0 for u in single[w[0]]}
        costs = {}

        def add(y, charge):
            if charge <= 2:
                for u in single[y]:
                    if charge < costs.get(u, 3):
                        costs[u] = charge

        for i in range(1, len(w)):
            for x, a in sub(w[:i]).items():
                for y, b in sub(w[i:]).items():
                    for out, c in pair.get((x, y), ()):
                        add(out, a+b+c)
                for j in range(i+1, len(w)):
                    for y, b in sub(w[i:j]).items():
                        for z, c in sub(w[j:]).items():
                            for out, e in triple.get((x, y, z), ()):
                                add(out, a+b+c+e)
        return costs

    def allowed(q):
        return any(roots & sub(q[i:]+q[:i]).keys() for i in range(len(q)))

    assert roots and all(allowed(bytes([a])) for a in roots)
    return allowed


def prefix(path):
    starts = set()
    moves = defaultdict(set)
    with path.open() as rows:
        for row in rows:
            a, b, p, mode, mask, dot = row.split()
            if p not in ('29', '30'):
                continue
            x, y = map(bytes.fromhex, (a, b))
            p, mask, dot = map(int, (p, mask, dot))
            assert len(y) == 2 and min(y) >= 128 and len(x) <= 3
            h = (0xa1 <= x[0] <= 0xa4 or 0xb0 <= x[0] <= 0xfa) and (mask >> 29) & 1
            d = len(x)-1-int(len(x) == 2 and (h or (mask >> 20) & 1))
            if d > 1 or min(x) < 128:
                continue
            assert not dot or (p == 30 and 0xb7 in x)
            if len(x) == 1 and x[0] == y[0] and p == 29:
                starts.add((y[1:], mask, 0, 0, 0))
            moves[x].add((y, d, mask, dot, p))
            if len(x) == 2 and x[1] == y[0]:
                moves[x[:1], 1].add((y[1:], d, mask, dot, p))
    return starts, moves


def reach(starts, moves, limit, joins):
    front = starts
    ends = set()
    total = 0
    for i in range(2, limit+1):
        nxt = set()
        room = 2*(limit+1-i)
        for q, v, phase, paid, joined in front:
            if phase < 2 and len(q) >= room and 0xb7 not in q[:room]:
                continue
            for r in range(1, min(2, len(q))+1):
                # The second list permits x to consume the first byte of y.
                groups = moves.get(q[:r], ()), moves.get((q[:r], 1), ()) if r == len(q) else ()
                for choices in groups:
                    for y, d, w, hit, p in choices:
                        u = joined + bool(v & w)
                        if u > joins or (phase and p == 29) or paid+d > 1:
                            continue
                        z = q[r:] + y
                        t = 2 if hit or phase == 2 else int(p == 30)
                        if t == 2:
                            assert paid+d == 1
                            ends.add(z)
                        nxt.add((z, v & w or w, t, paid+d, u))
        total += len(nxt)
        front = nxt
    return total, ends


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'cyclic-g-words.txt'
    tables(path)
    shared, pages = catalogue(path)
    seeds = predecessors(shared)
    possible = []
    for p, rules in pages.items():
        _, distances = checked_distances([(x, y[0], d) for x, y, d in rules])
        if min(distances.get((a, 0xa4, wrap), inf) for a, wrap in seeds) <= 3:
            possible.append(p)
    assert possible == [22]
    allowed = cyclic(pages[22])
    starts, moves = prefix(path)
    for limit, joins, count, distinct in [(21, 0, 262397, 97), (18, 1, 317722, 141)]:
        total, ends = reach(starts, moves, limit, joins)
        assert (total, len(ends)) == (count, distinct)
        assert not any(map(allowed, ends))
        print('Cells through', limit, 'joins through', joins,
              'noninitial states by depth', total, 'queues', distinct,
              'cyclic survivors on 22', 0, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
