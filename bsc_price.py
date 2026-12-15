"""Sharp 374 and 387-bit prices when 29 permits Byte. See BSC_PRICE.md."""
from collections import defaultdict
from functools import cache
from itertools import chain, product
from math import inf
from pathlib import Path

from cuts import proofs
from emit import render, stream
from gsc_price import TERMINAL, endings, inventory
from mappings import CODECS, HANZI, SHARED, alphabet, units
from near_miss import catalogue
from optimize import certify, solve
from pair_l import DOT, PAGES, checked_distances
from prefix_9 import parser

NATIVE = set(HANZI.values())
QUEUE = bytes.fromhex('a6a7a1a4a1a7')
BUDGET = 387 - 76


def indices():
    inventory()
    byte = {c: units(c)[29] for c, _ in alphabet() if not c.isascii() and 29 in units(c)}
    assert len(byte) == 7443 and all(byte[c] == y for c, y in HANZI.items())
    words = set(byte.values()) | set(SHARED.values())
    assert all(len(y) == 2 and min(y) >= 0xa1 and max(y) <= 0xfe for y in words)
    begin, undo = [defaultdict(set) for _ in range(2)], [defaultdict(set) for _ in range(2)]
    for s, table in enumerate((byte, SHARED)):
        for c, y in table.items():
            for x in set(units(c).values()):
                assert x != y[-1:] and 1 <= len(x) <= 3
                if min(x) >= 128:
                    begin[s][x[0]].add((x, y))
                if min(x) >= 0xa1 and max(x) <= 0xfe:
                    undo[s][y].add((x, y))
                    if x[-1:] == y[:1]:
                        undo[s][y[1:]].add((x[:-1], y))
    assert all(x[0] not in (0xae, 0xb1) for x, _ in chain.from_iterable(begin[1].values()))
    return begin, undo, words


def step(index, q):
    for x, y in index[q[0]]:
        if len(x) < len(q)+2 and (q+y).startswith(x):
            yield (q+y)[len(x):], y


def short(begin):
    byte, shared = begin
    starts = {y for x, y in chain.from_iterable(byte.values()) if x == y[:1]}
    assert starts <= NATIVE and {y[1] for y in starts} == {0xa6, 0xae, 0xb1}
    # Body and extra headers beyond the first declared Byte opening.
    # Byte only, Hanzi only, mixed ending in Byte, mixed ending in Hanzi.
    row = {y[1:]: [16, 17, inf, inf] for y in starts}
    marked = [{}, {}]
    for f in range(1, 11):
        for mixed in (False, True):
            active = {(q, False): min(cost[2:]) if mixed else cost[0]
                      for q, cost in row.items()}
            while active:
                nxt = {}
                for (q, hit), price in active.items():
                    if price+13+8 > BUDGET:
                        continue
                    for w, y in step(shared, q):
                        key = w, hit or y == DOT
                        if key[1]:
                            out = marked[mixed]
                            out[w] = min(out.get(w, inf), price+13)
                        nxt[key] = min(nxt.get(key, inf), price+13)
                active = nxt
        if f == 10:
            break
        nxt = {}
        for q, (b, h, mb, mh) in row.items():
            for w, y in step(byte, q):
                cost = nxt.setdefault(w, [inf]*4)
                cost[0] = min(cost[0], b+16)
                cost[2] = min(cost[2], 16+min(mb, h+12, mh+12))
                if y in NATIVE:
                    cost[1] = min(cost[1], h+13)
                    cost[3] = min(cost[3], 13+min(mh, b+16, mb+16))
        row = nxt
    assert len(row) == 48449 and list(map(len, marked)) == [133, 133]
    print('At ten pairs', len(row), 'leads, through ten', *(len(m) for m in marked),
          'marked leads', flush=True)
    return row, marked


def short_terminals(marked):
    hits = []
    for page in PAGES:
        rules = catalogue(page)
        _, pairs = checked_distances([(x, y[0], 1) for x, y in rules])
        query, clear = parser(rules, 40)
        for mixed, group in enumerate(marked):
            for q, price in group.items():
                t = (BUDGET-price)//8
                if len(q) > 1 and (pairs.get((q[-1], q[0], True), inf) > t or any(
                        pairs.get((a, b, False), inf) > t for a, b in zip(q, q[1:]))):
                    continue
                m = min((m for m, _ in query(q)), default=inf)
                if m <= t:
                    hits.append((mixed, 76+price+8*m, page, m, q.hex()))
        clear()
    assert sorted(hits) == [
        (0, 374, 22, 16, QUEUE.hex()),
        (0, 377, 22, 18, 'a1a7a6a7a1a4'),
        (0, 382, 22, 21, 'a6a1eca1a4a1a7'),
        (1, 387, 22, 16, QUEUE.hex()),
    ]
    print('Short terminal lower bounds', sorted(hits), flush=True)


def long_terminals(prefix, undo, words):
    # At least 11 pairs on 29. Both cases pay at least 13f+19.
    cap = (BUDGET-19-11*13-13)//8
    assert cap == 17 <= TERMINAL

    def valid(q):
        return q and all(q[i:i+2] in words for i in range(len(q)-2, -1, -2))

    counts, meetings = {}, []
    for page, wrap in product(PAGES, (False, True)):
        costs = endings(page, wrap)
        tried = set()
        for t in sorted(set(costs.values())):
            if t > cap:
                break
            row = {(q, False) for q, k in costs.items() if k == t and valid(q)}
            for s in range(1, 1+(BUDGET-19-11*13-8*t)//13):
                row = {(prev, hit or y == DOT) for q, hit in row for x, y in undo[1][q[-2:]]
                       if valid(prev := x+q[:-2])}
                before = {q for q, hit in row if hit}
                for extra in range(1, 1+(BUDGET-19-10*13-13*s-8*t)//13):
                    before = {prev for q in before for x, _ in undo[0][q[-2:]]
                              if valid(prev := x+q[:-2])}
                    tried.update(before)
                    for q in before & prefix.keys():
                        price = 76 + min(prefix[q]) + 13*(s+extra) + 8*t
                        meetings.append((page, t, s, extra, q.hex(), price))
                        assert price > 387
        if tried:
            counts[page, wrap] = len(tried)
    assert counts == {(7, False): 64, (22, False): 31239}
    assert meetings == [(22, 13, 1, 3, 'a7b2a1a7a7b7', 392)]
    print('Long terminal leads', counts, 'sole meeting', meetings[0], flush=True)


def winners(undo):
    """Trace all equality choices with original words and no extra identities."""
    @cache
    def before(q, f, s, need):
        if f+s == 0:
            return {b''} if not q and not need else set()
        if not q or len(q) > f+s:
            return set()
        return {prefix+y for x, y in undo[bool(s)][q[-2:]]
                for prefix in before(x+q[:-2], f-int(not s), max(0, s-1), need and y != DOT)}

    heads = set()
    for f in range(1, 11):
        for s in range(1, 13-f):
            for head in before(QUEUE, f, s, True):
                for modes in product((4, 13), repeat=f):
                    if 4 not in modes:
                        continue
                    if any(m == 13 and head[2*i:2*i+2] not in NATIVE for i, m in enumerate(modes)):
                        continue
                    price = 76 + 13*s + 8*16 - 12
                    for prev, mode in zip((0,)+modes, modes):
                        price += (13 if mode == 13 else 16)
                        if mode != prev:
                            price += 16 if mode == 13 else 12
                    if price == (387 if 13 in modes else 374):
                        heads.add((head, modes))
    lead = bytes.fromhex('a1b1a7a2bfb2d5e9a7b7a8a6a7b7a1a7a6a7a1a4a1a7')
    assert heads == {(lead, (4,)*9), (lead, (13,)+(4,)*8)}

    rules = catalogue(22)
    query, clear = parser(rules, 16)
    by = defaultdict(set)
    for x, y in rules:
        by[x[0]].add((x, y))

    @cache
    def after(q, t):
        if not q:
            return {b''} if not t else set()
        if t == 0 or not any(m <= t for m, _ in query(q)):
            return set()
        return {y+suffix for x, y in by[q[0]] if (q+y).startswith(x)
                for suffix in after((q+y)[len(x):], t-1)}

    tails = sorted(after(QUEUE, 16))
    clear()
    assert [c.hex() for c in tails] == [
        'b2c088a1d0d088a1d0a3a1d3b1c1d19f',
        'b2c0a4a1d0d088a1d0a3a1d3b1c1d19f',
    ]
    return lead, tails


def readers(lead, tails):
    out = Path('out/bsc')
    out.mkdir(exist_ok=True, parents=True)
    a, s = lead[:18], lead[18:]
    for i, c in enumerate(tails, 1):
        raw = lead+c
        text = a.decode(CODECS[29]) + s.decode('euc_kr') + c.decode(CODECS[22])
        assert len(text) == 27 and len(raw) == 38
        assert [p['bits'] for p in proofs(text, raw, False)] == [856, 1035, 1037]
        for expanded, v, bits in ((False, 8, 856), (True, 4, 374)):
            version, plan, png = certify(text, raw, 'Q', expanded)
            assert (version, plan.bits) == (v, bits)
            (out/f'{i}-{bits}.png').write_bytes(png)
        assert plan.segments == ((29, 4, a), (30, 13, s), (22, 4, c))
        mixed = ((29, 13, a[:2]), (29, 4, a[2:]), (30, 13, s), (22, 4, c))
        assert HANZI[text[0]] == a[:2]
        for b, v in enumerate((5, 10, 27)):
            assert solve(text, raw, b, False).bits == (856, 1035, 1037)[b]
            assert solve(text, raw, b, True).bits == (374, 392, 394)[b]
            assert len(stream(v, mixed)) == (387, 407, 411)[b]
        (out/f'{i}-387.png').write_bytes(render(text, raw, 'Q', 5, mixed))
        print(i, text, raw.hex(), '8-Q to 4-Q or 5-Q, both readers passed', flush=True)


def verify():
    begin, undo, words = indices()
    prefix, marked = short(begin)
    short_terminals(marked)
    long_terminals(prefix, undo, words)
    readers(*winners(undo))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
