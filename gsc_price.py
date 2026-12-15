"""Sharp 649-bit price of ordinary Hanzi, shared Hanzi, then one byte page.

See GSC_PRICE.md. C++ checks through 32 Hanzi cells and writes every
first visit through 21. The inverse check handles 33 or more cells.
"""
from collections import defaultdict
from functools import cache
from math import inf
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from cuts import factors, packing, proofs
from emit import render, stream
from mappings import CODECS, HANZI, SHARED, units
from near_miss import catalogue
from optimize import certify, solve
from pair_l import DOT, PAGES, SEEDS, checked_distances, predecessors
from prefix_9 import parser
from prefix_26 import exact
from round_price import N, arcs, passes


G = bytes.fromhex('a1b1a1c0a1a6c0a1b3d8a1b1b3d8a1b1d2b4d8a1b1d2a1b0d8a1a1c0d2a1b7c8a1b1a1b1e9d1a1b1')
C = bytes.fromhex('c8a7a7e9d1a7a1a4c8a7f7d1c0aac8a7bfd1d08cc8ddd18dc8ddfdd8eda7e8fdf6a7b3d19f')
QUEUE = bytes.fromhex('c8a1b1a1b1e9d1a1b1a1a4')
ALL = set(HANZI.values()) | set(SHARED.values())
TERMINAL = (664 - 80 - 33*13)//8
ROOM = 664 - 80 - 21*13


def example():
    return G.decode(CODECS[29]) + '·' + C.decode(CODECS[22]), G + DOT + C


def witness():
    text, raw = example()
    assert (len(text), len(raw), len(G), len(C)) == (58, 79, 40, 37)
    [(g, old)] = factors(text, raw, False)
    assert not g and b''.join(x for x, _ in old[:21]) + QUEUE == G + DOT
    (g, longer), (h, shorter) = factors(text, raw, True)
    assert not (g or h) and packing(longer, g, 0)['bits'] == 1614
    assert all(len(x) == 2 and (29, 13) in ls and (20, 8) not in ls
               for x, ls in shorter[:20])
    assert shorter[2][1] == {(29, 4), (29, 13)}
    assert shorter[20] == (DOT, {(30, 13)})
    assert all(len(x) == 1 and (22, 4) in ls for x, ls in shorter[21:])
    prices = (1614, 1916, 1926), (649, 661, 665)
    assert tuple(p['bits'] for p in proofs(text, raw, False)) == prices[0]
    out = Path('out/gsc')
    out.mkdir(exist_ok=True, parents=True)
    for expanded, versions in ((False, (9, 11, 13, 16)), (True, (5, 5, 7, 8))):
        for band, price in enumerate(prices[expanded]):
            plan = solve(text, raw, band, expanded)
            assert len(stream((9, 10, 27)[band], plan.segments)) == plan.bits == price
            if expanded:
                assert plan.segments == ((29, 13, G), (30, 13, DOT), (22, 4, C))
        name = 'expanded' if expanded else 'base'
        for level, expected in zip('LMQH', versions):
            v, plan, png = certify(text, raw, level, expanded)
            assert v == expected and plan.bits == prices[expanded][int(v >= 10)]
            (out/f'{name}-{level}.png').write_bytes(png)
            print(name, level, v, plan.bits, 'both readers passed', flush=True)


def byte_control():
    """The first 29 segment cannot be broadened to general Byte."""
    a = bytes.fromhex('a1b1a7a2bfb2d5e9a7b7a8a6a7b7a1a7a6a7')
    b = bytes.fromhex('a1a4a1a7')
    c = bytes.fromhex('b2c088a1d0d088a1d0a3a1d3b1c1d19f')
    text = '”Б坎臻ХéХ¨Η·¨ІА€ЎРР€ЎРЈЎУ±БСџ'
    raw = a + b + c
    assert 'Б' not in HANZI and HANZI[text[0]] == a[:2]
    out = Path('out/gsc')
    out.mkdir(exist_ok=True, parents=True)
    for expanded, v, bits in ((False, 8, 856), (True, 4, 374)):
        version, plan, png = certify(text, raw, 'Q', expanded)
        assert (version, plan.bits) == (v, bits)
        (out/f'control-{bits}.png').write_bytes(png)
        if expanded:
            assert plan.segments == ((29, 4, a), (30, 13, b), (22, 4, c))
    split = ((29, 13, a[:2]), (29, 4, a[2:]), (30, 13, b), (22, 4, c))
    assert len(stream(5, split)) == 387
    (out/'control-387.png').write_bytes(render(text, raw, 'Q', 5, split))
    print('Byte on 29 control, 856 to 374 or 387 bits at Q, both readers passed', flush=True)


def inventory():
    assert SHARED['·'] == DOT
    assert all(c == '·' or HANZI[c] == y for c, y in SHARED.items())
    assert all(len(y) == 2 and min(y) >= 0xa1 and max(y) <= 0xfe for y in ALL)
    shared = []
    rows = set()
    for s, table in enumerate((HANZI, SHARED)):
        for c, y in table.items():
            for x in set(units(c).values()):
                assert not c.isascii() and 1 <= len(x) <= 3 and x != y[-1:]
                if s:
                    native = len(x) == 2 and x in (HANZI.get(c), units(c).get(20))
                    shared.append((x, y, len(x)-1-native))
                if min(x) >= 128:
                    rows.add((x, y, s, int(c == '·')))
    predecessors(shared)
    assert {x.hex() for x, y, _, hit in rows if hit} == {'b7', 'c2b7'}
    assert {y[1] for x, y, _, _ in rows if x == y[:1]} == {0xa6, 0xae, 0xb1}
    assert len(rows) == 19715
    return sorted(rows)


def forward(rows):
    """Check all short prefixes and read the unpruned intersection set."""
    prefix = [set(), set()]
    Path('.tmp').mkdir(exist_ok=True)
    with TemporaryDirectory(dir='.tmp') as name:
        dst = Path(name)
        exe, data, meet = dst/'check', dst/'rules', dst/'prefix'
        run(['g++', '-std=c++20', '-O3', 'gsc_price.cpp', '-o', exe], check=True)
        with data.open('w') as f:
            print(len(rows), file=f)
            for x, y, s, hit in rows:
                print(x.hex(), y.hex(), s, hit, file=f)
            print(len(PAGES), file=f)
            for p in PAGES:
                rules = catalogue(p)
                _, pairs = checked_distances([(x, y[0], 1) for x, y in rules])
                print(p, len(rules), len(pairs), file=f)
                for x, y in sorted(rules):
                    print(x.hex(), y[0], file=f)
                for (a, b, wrap), d in pairs.items():
                    assert d < inf
                    print(a, b, int(wrap), d, file=f)
        with data.open() as f:
            run([exe, meet], stdin=f, check=True)
        with meet.open() as f:
            for line in f:
                s, n, word = line.split()
                assert 1 <= int(n) <= 21
                prefix[int(s)].add(bytes.fromhex(word))
    assert [len(a) for a in prefix] == [765873, 820]
    return prefix


def endings(page, wrap):
    """Expand all affordable substitutions in the synchronized pass proof."""
    def edges(c, split):
        if 0xa1 <= c <= 0xfe:
            yield from arcs(c, split)

    trace = {}
    rules = [(x, y, 0) for x, y in catalogue(page)]
    minimum = passes(rules, wrap, 8*TERMINAL, None, trace=trace, edges_for=edges)
    if minimum == inf:
        return {}
    history = trace['history']
    rev = defaultdict(set)
    for x, y, _ in rules:
        rev[y[0]].add(x)
    end = 6 if wrap else 2

    @cache
    def expand(c, h, i, j, cap):
        result = {}

        def store(u, w, k):
            if k <= cap and k < result.get((u, w), inf):
                result[u, w] = k

        if h == 0:
            if i < N:
                if (i, j) in edges(c, wrap) or (j == N and (i, end) in edges(c, wrap)):
                    store(bytes([c]), b'', 0)
            elif j >= N:
                for x in rev[c]:
                    states = {i-N}
                    for a in x:
                        states = {v for u, v in edges(a, wrap) if u in states}
                    if j-N in states:
                        store(b'', x, 1)
            return result

        def paths(x, at, left):
            if not x:
                if at == j:
                    yield ()
                return
            for (b, d), bits in history[h-1][x[0]].get(at, {}).items():
                assert not d and bits % 8 == 0
                cost = bits//8
                if cost <= left:
                    for rest in paths(x[1:], b, left-cost):
                        yield ((x[0], at, b, cost),) + rest

        for x in rev[c]:
            for path in paths(x, i, cap-1):
                slack = cap-1-sum(cost for _, _, _, cost in path)
                row = {(b'', b''): 1}
                for a, start, stop, cost in path:
                    child = expand(a, h-1, start, stop, cost+slack)
                    nxt = {}
                    for (u, w), k in row.items():
                        for (v, z), n in child.items():
                            key = u+v, w+z
                            if k+n <= cap and k+n < nxt.get(key, inf):
                                nxt[key] = k+n
                    row = nxt
                for (u, w), k in row.items():
                    store(u, w, k)
        return result

    out = {}
    for h, matrix in enumerate(history):
        for root, _ in trace['roots']:
            for i in range(N):
                if matrix[root].get(i, {}).get((i+N, 0), inf) > 8*(TERMINAL-1):
                    continue
                for (u, w), k in expand(root, h, i, i+N, TERMINAL-1).items():
                    if k+1 < out.get(w+u, inf):
                        out[w+u] = k+1
    assert 8*min(out.values()) == minimum
    expand.cache_clear()
    return out


def backward(rows, prefix):
    assert (TERMINAL, ROOM) == (19, 311)
    allow = [defaultdict(set), defaultdict(set)]
    for x, y, s, dot in rows:
        allow[s][y].add((x, dot))
        if len(x) > 1 and x[-1:] == y[:1]:
            allow[s][y[1:]].add((x[:-1], dot))

    first, counts = {}, {}
    for page in PAGES:
        for wrap in (False, True):
            words = endings(page, wrap)
            if words:
                counts[page, wrap] = len(words)
            for q, t in words.items():
                first[q] = min(t, first.get(q, inf))
    assert counts == {(7, False): 96, (22, False): 80331, (22, True): 8}
    print('Endings through 19 bytes', counts, flush=True)

    def search(t):
        seen = [set(), set()]

        def add(s, q):
            if q in seen[s] or (s and 0xa4 not in q):
                return
            if min(q) < 0xa1 or max(q) > 0xfe:
                return
            if any(q[i:i+2] not in ALL for i in range(len(q)-2, -1, -2)):
                return
            assert q not in prefix[s], (s, q.hex(), t)
            seen[s].add(q)
            nxt.append((s, q))

        nxt = []
        for q, k in first.items():
            if k == t:
                add(1, q)
        starts = len(nxt)
        for _ in range((ROOM-8*t)//13):
            row, nxt = nxt, []
            for s, q in row:
                for x, dot in allow[s][q[-2:]]:
                    prev = x + q[:-2]
                    add(s, prev)
                    if dot:
                        add(0, prev)
        return starts, len(seen[0]), len(seen[1])

    totals = [search(t) for t in sorted(set(first.values()))]
    print('Seeds, pre-dot and post-dot visits with empty intersection',
          *(sum(x) for x in zip(*totals)), flush=True)


def crossing():
    """The final retained C step cannot overtake the base boundary."""
    cases = set()
    for p in PAGES:
        rules = catalogue(p)
        targets = {}
        for x, y in rules:
            if len(x) == 3 and x[1:2] == y:
                cases.add((p, x.hex()))
                targets[x[:1]] = 1
        if targets:
            _, pairs = checked_distances([(x, y[0], 1) for x, y in rules], targets)
            assert all((a, 0xa4, w) not in pairs for a, w in SEEDS)
    assert cases == {(13, 'e0b898'), (16, 'e1b997'), (16, 'e1ba83')}
    print('All three possible final crossings excluded', flush=True)


def run_bounds():
    """Count runs up to first alignment on any surviving path through 664."""
    def mask(c, x):
        return sum(1 << p for p, w in units(c).items() if w == x)

    def append(table, prior, labels):
        assert labels
        for m, v in prior.items():
            new = (m & labels) or labels
            table[new] = min(table.get(new, inf), v + int(not (m & labels)))

    rev = [defaultdict(list), defaultdict(list)]
    starts = set()
    for s, table in enumerate((HANZI, SHARED)):
        for c, y in table.items():
            for x in set(units(c).values()):
                if min(x) < 0xa1 or max(x) > 0xfe:
                    continue
                labels = mask(c, x)
                if x == y[:1]:
                    starts.add(labels)
                rev[s][y].append((x, c == '·', labels))
                if x[-1:] == y[:1]:
                    rev[s][y[1:]].append((x[:-1], c == '·', labels))
    assert starts == {1 << p for p in (9, 15, 21)}

    @cache
    def before(q, n, s):
        if n == 0:
            return {0: 0} if not q and not s else {}
        if n < len(q) or not q or (s and 0xa4 not in q):
            return {}
        res = {}
        for x, dot, labels in rev[s][q[-2:]]:
            prev = x + q[:-2]
            append(res, before(prev, n-1, s), labels)
            if dot:
                append(res, before(prev, n-1, False), labels)
        return res

    rules = catalogue(22)
    test, clear = parser(rules, 38)
    idx = defaultdict(set)
    for x, y in rules:
        idx[x[0]].add((x, y, mask(y.decode(CODECS[22]), x)))

    @cache
    def after(q, t):
        if not q:
            return {0: 0} if t == 0 else {}
        if t < 1 or not any(k <= t for k, _ in test(q)):
            return {}
        row = {}
        for x, y, labels in idx[q[0]]:
            if (q+y).startswith(x):
                append(row, after((q+y)[len(x):], t-1), labels)
        return row

    left = [min(before(QUEUE, n, True).values()) for n in (21, 22)]
    right = [min(after(QUEUE, t).values()) for t in (37, 38)]
    assert left == [17, 18] and right == [24, 23]
    clear()
    before.cache_clear()
    after.cache_clear()
    costs = [(x, y, len(x)-1-h-k) for (x, y), (h, k) in rules.items()]
    assert exact(QUEUE, 38, costs, 10) == inf
    assert exact(QUEUE, 38, costs, 11) == 37
    assert 8*79 + 32*(min(left)+min(right)-1) - 9*11 - 12 == 1769 > 1728
    assert 8*81 + 15*11 + 5 == 818 < 4*1857 - 3*2192
    print('Greedy runs', left, right, 'minimum terminal excess 11', flush=True)


def verify():
    witness()
    byte_control()
    rows = inventory()
    crossing()
    run_bounds()
    backward(rows, forward(rows))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
