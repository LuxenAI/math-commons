"""Sharp join-dependent prices of a direct C exit. See NOJOIN38.md."""
from collections import defaultdict
from heapq import heappop, heappush
from math import inf
from pathlib import Path
from typing import NamedTuple

from cuts import factors
from emit import render, stream
from mappings import CODECS, HANZI, ONE, SHARED, units
from optimize import capacity, certify, solve
from pair_l import DOT


class Word(NamedTuple):
    x: bytes
    y: bytes
    v: int
    d: int


def word(c, x, y):
    v = sum(1 << p for p, b in units(c).items() if b == x)
    native = len(x) == 2 and (x == HANZI.get(c) or x == units(c).get(20))
    assert v and 1 <= len(x) <= 3
    return Word(x, y, v, len(x)-1-native)


def inventory():
    shared = defaultdict(list)
    rules = []
    for c, y in SHARED.items():
        for x in sorted(set(units(c).values())):
            r = word(c, x, y)
            if r.d == 0:
                assert 0xa4 not in x and (y == DOT or 0xa4 not in y)
                shared[y].append(r)
    assert len(shared[DOT]) == 1 and shared[DOT][0].x == b'\xb7'
    assert {r.y[-1] for group in shared.values() for r in group if r.x[-1] == 0xa1} == {
        0xa1, 0xae, 0xb1}
    for c, pages in ONE.items():
        if 22 in pages and not c.isascii():
            for x in sorted(set(units(c).values())):
                r = word(c, x, pages[22])
                assert len(r.y) == 1
                if r.y in x[1:]:
                    assert len(x) == 2 and x.endswith(r.y)
                rules.append(r)
    return shared, rules


def distances(rules, *, reverse=False, per_word=1):
    # Forward costs to produce a pair, or a single descendant of both marks.
    assert per_word in (0, 1)
    first, last, merge, single = [defaultdict(list) for _ in range(4)]
    for x, y, _, d in rules:
        edge = y[0], 128*d+per_word
        first[x[0]].append(edge)
        last[x[-1]].append(edge)
        for a in x:
            single[a].append(edge)
        if len(x) > 1:
            merge[x[-1], x[0], 1].append(edge)
            for a, b in zip(x, x[1:]):
                merge[a, b, 0].append(edge)
    dist, heap = {}, []

    def add(a, b, tag, cost):
        key = a, b, tag
        if cost < dist.get(key, inf):
            dist[key] = cost
            heappush(heap, (cost, key))

    if reverse:
        # Only the unwrapped pair survives the reverse shared run.
        add(0xa4, 0xa1, 0, 0)
    else:
        add(0xa1, 0xa4, 0, 0)
        for a in (0xa1, 0xae, 0xb1):
            add(a, 0xa4, 1, 0)
    while heap:
        cost, key = heappop(heap)
        if cost != dist[key]:
            continue
        a, b, tag = key
        if tag == 2:
            for y, fee in single[a]:
                add(y, 0, 2, cost+fee)
        else:
            for y, fee in merge[key]:
                add(y, 0, 2, cost+fee)
            if tag == 1:
                for y, fee in first[b]:
                    add(a, y, 0, cost+fee)
            else:
                for y, fee in last[a]:
                    add(y, b, 1, cost+fee)

    def allows(q, d, remaining):
        budget = 128*d+remaining
        if any(dist.get((a, 0, 2), inf) <= budget for a in q):
            return True
        if len(q) > 1 and dist.get((q[-1], q[0], 1), inf) <= budget:
            return True
        return any(dist.get((a, b, 0), inf) <= budget for a, b in zip(q, q[1:]))

    return allows


def search(shared, rules, allows, joins, limit, wanted):
    def accepts(q, v, u):
        # Undo a zero-d S suffix, stopping as soon as the dot can be undone.
        # No rule can put A4 back into the residual. It approaches the end
        # by two places with each inverse non-dot step.
        if DOT not in q and not q.startswith(b'\xa4'):
            return False
        for x, y, w, _ in shared.get(q[-2:], ()):
            used = u+bool(v & w)
            if used <= joins and (y == DOT or accepts(x+q[:-2], v & w or w, used)):
                return True
        return False

    pred, by_last = {}, defaultdict(list)
    for r in rules:
        by_last[r.y[0]].append(r)
        if len(r.x) > 1 and r.x.endswith(r.y):
            pred[r.x[:-1], r.v, r.d, 0] = r, None
    assert len(pred) == 3
    front = list(pred)
    for count in range(1, limit+1):
        goals = [s for s in front if s[2] == 3 and accepts(s[0], s[1], s[3])]
        if goals:
            assert count == limit
            print('Join cap', joins, 'first C count', count, 'states', len(pred),
                  'accepted states', len(goals), flush=True)
            here = next(s for s in goals if s[0] == wanted)
            tail = []
            while here is not None:
                r, here = pred[here]
                tail.append(r)
            return [shared[DOT][0]]+tail
        nxt = []
        for q, v, d, u in front:
            for r in by_last[q[-1]]:
                used = u+bool(v & r.v)
                if d+r.d > 3 or used > joins:
                    continue
                z = r.x+q[:-1]
                key = z, v & r.v or r.v, d+r.d, used
                if key not in pred and allows(z, 3-d-r.d, limit-count-1):
                    pred[key] = r, (q, v, d, u)
                    nxt.append(key)
        front = nxt
    raise AssertionError('No witness')


# Two exact openings, found by meeting forward and backward at a queue.
OPEN = {
    'b7b7aea7': [
        ('a1','a1b1',30,13), ('b1','e0',15,4), ('e0','a8a1',29,4),
        ('a8','c5a1',26,4), ('a1','91',22,4), ('c5','a7b7',29,4),
        ('a1','b7',4,4), ('91a7','aea7',28,4)],
    'b78ba7': [
        ('a1','a1a5',28,4), ('a5','c48b',26,4), ('c4','a7a5',29,4),
        ('8ba7','a64a',28,4), ('a5','a1',18,4), ('a64a','e58ca1',26,4),
        ('a1','b7',4,4), ('e58ca1','8ba7',20,8)]}


def example(q0, tail, joins):
    level = 'M'
    text, raw, pieces = '', b'', []
    for a, b, p, mode in OPEN[q0]:
        x, y = bytes.fromhex(a), bytes.fromhex(b)
        c = y.decode('euc_kr' if p == 30 else CODECS[p])
        assert (SHARED[c] if p == 30 else units(c)[p]) == y
        assert x in units(c).values()
        text += c
        raw += x
        pieces.append((p, mode, y))
    q = bytes.fromhex(q0)
    assert b''.join(y for _, _, y in pieces) == raw+q
    mask = used = 0
    for i, r in enumerate(tail):
        assert q and (q+r.y).startswith(r.x)
        q = (q+r.y)[len(r.x):]
        used += bool(mask & r.v)
        mask = mask & r.v or r.v
        text += r.y.decode('cp1251' if i else 'euc_kr')
        raw += r.x
    assert not q and used == joins and sum(r.d for r in tail) == 3
    pieces += [(30, 13, DOT), (22, 4, b''.join(r.y for r in tail[1:]))]
    assert b''.join(y for _, _, y in pieces) == raw
    v = next(i for i in range(1, 41) if len(stream(i, pieces)) <= capacity(i, level))
    old = tuple(bytes.fromhex(a) for a, _, _, _ in OPEN[q0])+tuple(r.x for r in tail)
    assert {tuple(x for x, _ in chain) for _, chain in factors(text, raw, False)} == {old}
    shown = render(text, raw, level, v, pieces)
    strict_v, strict, base = certify(text, raw, level, False)
    opt_v, opt, optimum = certify(text, raw, level)
    narrow = solve(text, raw, 0, False)
    middle = solve(text, raw, 1, False)
    assert (narrow.bits if strict_v < 10 else middle.bits) == strict.bits
    assert strict_v > v and v == opt_v and opt.segments[-2:] == tuple(pieces[-2:])
    print('Raw', raw.hex())
    print('Strict narrow and middle', narrow.bits, middle.bits)
    print('M level, bits and versions, strict', strict.bits, strict_v,
          'displayed', len(stream(v, pieces)), v, 'expanded minimum', opt.bits, opt_v)
    for name, data in [('strict', base), ('displayed', shown), ('minimum', optimum)]:
        Path(f'out/join-{joins}-{name}.png').write_bytes(data)


def verify():
    Path('out').mkdir(exist_ok=True)
    shared, rules = inventory()
    allows = distances(rules)
    for u, limit in enumerate((38, 37, 16, 15)):
        q = 'b7b7aea7' if u < 2 else 'b78ba7'
        tail = search(shared, rules, allows, u, limit, bytes.fromhex(q)[1:]+DOT)
        example(q, tail, u)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
