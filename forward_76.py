"""Forward UTF-8, shared Hanzi and one single-byte page. See FORWARD_76.md."""
from collections import defaultdict
from functools import cache
from math import inf
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from larger import TMP, tables
from guess import agrees
from mappings import CODECS, SHARED, clean, units
from optimize import HEADER, capacity
from pair_l import DOT, catalogue, checked_distances, predecessors
from round_price import LEADS, WORDS, passes
from utf8_76 import write_words

CEILINGS = {'L': 658, 'M': 554, 'Q': 498, 'H': 396}
MAX_WORDS = 54
STATES = 15


def profiles(level, cap):
    x, z = capacity(9, level)+1, capacity(10, level)
    headers = 3*12 + 2*HEADER[4][0] + HEADER[13][0]
    assert headers == 76
    data = cap-headers
    assert 5*data < 2*x
    for m in range(1, data//8+1):
        for h in range(1, (data-8*m)//13+1):
            for b in range(2, (data-8*m-13*h)//8+1):
                n = m+2*h+b
                assert n < 128
                for s in range((b+3)//4, b//2+1):
                    g = 8*n + 24*(m+h+s)
                    excess = h+b-s
                    reserve = 3*max(0, b-3*s)
                    d = (8*n+15*excess-4*x+3*z-4*((g-x)%3))//15
                    d = min(excess, d)-reserve
                    if g < x or d < 2:
                        continue
                    assert m <= MAX_WORDS
                    yield m, h, excess-reserve, d


def exterior(level, cap):
    """Add ASCII in the declared Byte groups and neutral runs at the ends.

    For fixed non-ASCII counts, the remaining price q covers 8a Byte
    bits plus all neutral headers and data. For a nonempty neutral part
    apply the endpoint bound from FORWARD_76.md.
    """
    x, z = capacity(9, level)+1, capacity(10, level)
    data = cap-76
    assert 5*data < 2*x
    # The unweighted pass bound checks at least nine active C words.
    for m in range(9, data//8+1):
        for h in range(1, (data-8*m)//13+1):
            for b in range(2, (data-8*m-13*h)//8+1):
                n = m+2*h+b
                q = data-8*(m+b)-13*h
                assert n < 128 and n+3*q//10 < 256
                for s in range((b+3)//4, b//2+1):
                    g = 8*n + 24*(m+h+s)
                    if g+q < x:
                        continue
                    excess = h+b-s
                    reserve = 3*max(0, b-3*s)
                    v = 8*n+15*excess-4*x+3*z
                    for a in range(1, q//8+1):
                        if g+8*a < x:
                            continue
                        bound = v+13*a
                        if a <= 4:
                            bound = v+8*a-4*((g+8*a-x)%3)
                        d = min(excess, bound//15)-reserve
                        if d >= 2:
                            assert m <= MAX_WORDS
                            yield False, m, h, excess-reserve, d
                    if q >= 18:
                        k = (q-18)//8
                        d = min(excess, (v+q+5*k)//15)-reserve
                        if d >= 2:
                            assert m <= MAX_WORDS
                            yield True, m, h, excess-reserve, d


def check_exterior():
    # All assignments give identical single bytes to ASCII. A shifted
    # Latin-1 prefix can contain only one high word before a declaration.
    for c in map(chr, range(128)):
        if clean(c):
            assert set(units(c).values()) == {c.encode()}
    starts = {chr(i).encode() for i in range(128, 256)
              if clean(chr(i)) and chr(i).encode()[0] == i}
    assert starts == {b'\xc3\x83'} and not clean(chr(0x83))
    assert agrees(b'\xc3', -3)
    assert all(agrees(b'A'*n+b'\xc3', -3) for n in range(256))

    # Numeric and Alphanumeric middle headers dominate their narrow
    # counterparts. The shortest neutral costs 18 bits. Every retained
    # neutral contributes at most 13 per residual ASCII scalar.
    for mode in (1, 2):
        small, middle, _ = HEADER[mode]
        for n in range(1, 256):
            body = (10*n+2)//3 if mode == 1 else (11*n+1)//2
            assert small+body >= 18 and 3*body >= 10*n
            assert middle >= small
            assert 4*small-3*middle+body <= 13*n


def limits(rows, first, inner):
    # The terminal C word has length two. Each length-three word
    # consumes two units of d, giving e <= m+floor(d/2).
    prices, allowance = defaultdict(int), defaultdict(int)
    for m, h, excess, d in rows:
        if m < first:
            continue
        for e in range(1, min(excess, 2*m-1, m+d//2)+1):
            w = m+2*min(d, e)
            if inner:
                if e <= 2*h:
                    prices[e] = max(prices[e], 2*w-e)
            elif e > 2*h and e+(h-1)//2 <= excess:
                prices[e] = max(prices[e], 2*w-e)
                for t in range((h-1)//2, excess-e+1):
                    key = h, e, t
                    allowance[key] = max(allowance[key], m+2*d)
    for (h, e, t), w in allowance.items():
        assert w <= allowance[h, e, (h-1)//2]
    return prices, allowance


def cells(c):
    for i, x in enumerate(LEADS, 3):
        if c == x:
            yield 6, i
            yield 2, i+4
        if bytes((x, c)) in WORDS:
            yield i, 6
            yield i+4, 2
    if c == 0xa1:
        yield 6, 1
    if c == 0xa4:
        yield 1, 2


def contained(c, wrap=False):
    assert not wrap
    if any(y[1] == c for y in WORDS):
        yield 0, 6
    if c == 0xa4:
        yield 0, 2
    for i, x in enumerate(LEADS, 3):
        if c == x:
            yield 0, i
    if c == 0xa1:
        yield 0, 1
    yield from cells(c)


def overflow(c, wrap=False):
    assert not wrap
    if 0x80 <= c <= 0xbf:
        yield 0, 11
        yield 0, 6
        yield 11, 6
        yield 12, 6
        yield 13, 12
    elif 0xc2 <= c <= 0xef:
        i = 12 if c < 0xe0 else 13
        yield 0, i
        yield 6, i
    yield from cells(c)


def weighted_layers(rules, limit, edges):
    """Sparse minimum cost matrices, indexed by a complete pass count."""
    moves = defaultdict(list)
    terminals = set()
    for x, y, d in rules:
        w = 2+4*d-(len(x)-1)
        assert min(x) >= 128 and len(y) == 1 and w >= 1
        if len(x) > 1 and x.endswith(y):
            assert len(x) == 2
            terminals.add((x[0], w))
        moves[y[0]].append((x, w))

    def put(matrix, i, j, price):
        if price <= limit:
            row = matrix.setdefault(i, {})
            row[j] = min(row.get(j, inf), price)

    def product(a, b):
        out = {}
        for i, row in a.items():
            for j, u in row.items():
                for k, v in b.get(j, {}).items():
                    put(out, i, k, u+v)
        return out

    layer = {c: {} for c in range(128, 256)}
    for c in layer:
        for i, j in edges(c):
            put(layer[c], i, j, 0)
            if j == 2:
                put(layer[c], i, STATES, 0)
        for x, w in moves[c]:
            for i, j in paths(x, edges):
                put(layer[c], i+STATES, j+STATES, w)
    history = [layer]
    for _ in range(1, min(limit, MAX_WORDS)):
        nxt = {c: {} for c in layer}
        for c, options in moves.items():
            for x, w in options:
                matrix = layer[x[0]]
                for letter in x[1:]:
                    matrix = product(matrix, layer[letter])
                for i, row in matrix.items():
                    for j, price in row.items():
                        put(nxt[c], i, j, price+w)
        layer = nxt
        history.append(layer)
    return moves, terminals, history


@cache
def paths(x, edges):
    arcs = set(edges(x[0]))
    for c in x[1:]:
        arcs = {(i, j) for a, j in edges(c) for i, k in arcs if k == a}
    return arcs


def links(layer, options, i, j, cap):
    """All productions, and slack after paying the children's minima."""
    for x, w in options:
        if w > cap:
            continue

        def follow(k, state, left, children):
            if k == len(x):
                if state == j:
                    yield w, children, left
                return
            for r, d in layer[x[k]].get(state, {}).items():
                if d <= left and (k+1 < len(x) or r == j):
                    step = (x[k], state, r, d)
                    yield from follow(k+1, r, left-d, children+(step,))

        yield from follow(0, i, cap-w, ())


def write_graph(rules, limit, edges, path):
    """Share every subproblem over all its possible caller budgets.

    Descend through the minimum matrices to find the greatest budget
    needed for each depth, letter and state pair. On the way back up,
    retain every production within that budget. The caller's actual
    price cap is enforced again during expansion.
    """
    moves, terminals, history = weighted_layers(rules, limit, edges)
    need = [{} for _ in history]
    roots = []
    for n, layer in enumerate(history):
        for c, w in terminals:
            for i in range(STATES):
                if layer[c].get(i, {}).get(i+STATES, inf) <= limit-w:
                    key = (c, i, i+STATES)
                    need[n][key] = max(need[n].get(key, 0), limit-w)
                    roots.append((n, key, w))
    for n in range(len(history)-1, 0, -1):
        for (c, i, j), cap in need[n].items():
            for _, children, spare in links(history[n-1], moves[c], i, j, cap):
                for a, u, v, d in children:
                    key = (a, u, v)
                    need[n-1][key] = max(need[n-1].get(key, -1), spare+d)

    nodes, sequence, bounds = {}, [], []
    previous, accepted = {}, set()
    for n, layer in enumerate(history):
        memo = {}
        for (c, i, j), cap in need[n].items():
            low = layer[c][i][j]
            leaves, productions = {}, {}
            if n == 0:
                if i < STATES:
                    leaves[bytes([c]), 1] = 0
                else:
                    for x, w in moves[c]:
                        if w <= cap and (i-STATES, j-STATES) in paths(x, edges):
                            leaves[x, 0] = min(w, leaves.get((x, 0), inf))
            else:
                for w, children, _ in links(history[n-1], moves[c], i, j, cap):
                    sub = tuple(previous[a, u, v] for a, u, v, d in children)
                    productions[sub] = min(w, productions.get(sub, inf))
            assert leaves or productions
            key = (tuple(sorted((w, u, a.hex()) for (a, u), w in leaves.items())),
                   tuple(sorted((w, sub) for sub, w in productions.items())))
            if key not in nodes:
                nodes[key] = len(nodes)
                sequence.append(key)
                bounds.append([low, cap])
            index = nodes[key]
            assert bounds[index][0] == low
            bounds[index][1] = max(bounds[index][1], cap)
            memo[c, i, j] = index
        for depth, key, w in roots:
            if depth == n:
                accepted.add((w, memo[key]))
        previous = memo
        need[n].clear()
    with path.open('w') as out:
        print(len(nodes), len(accepted), limit, file=out)
        for i, (leaves, productions) in enumerate(sequence):
            print(*bounds[i], len(leaves), len(productions), file=out)
            for row in leaves:
                print(*row, file=out)
            for w, children in productions:
                print(w, len(children), *children, file=out)
        for w, index in sorted(accepted):
            print(w, index, file=out)
    return len(nodes), len(accepted)


def spellings(shared, words):
    # The UTF suffix can use only bytes below F0. Before reaching that
    # suffix, a contained pending string can include higher S bytes.
    write_words(shared, words)
    with words.open('a') as out:
        for x, y, d in shared:
            if min(x) >= 128 and max(x) >= 240:
                print(30, x.hex(), y.hex(), d, file=out)


def pages_and_checks(table, words):
    tables(table)
    shared, pages = catalogue(table)
    spellings(shared, words)
    assert all(not x.startswith(y) and not x.endswith(y)
               for x, y, _ in shared if len(x) > len(y))
    exits = {y[len(x):] for x, y, _ in shared if len(x) < len(y) and y.startswith(x)}
    assert exits == {b'\xae', b'\xb1'}
    assert all(x[:1] not in exits for x, y, _ in shared)
    assert all(not y.startswith(x) for x, y, _ in shared if y == DOT)
    fees = predecessors(shared)
    allowed = {}
    for p, row in pages.items():
        rules = [(x, y, d) for x, y, d in row if min(x) >= 128]
        assert all(len(x) <= 3 and (not x.endswith(y) or len(x) <= 2)
                   for x, y, d in rules)
        _, pairs = checked_distances([(x, y[0], d) for x, y, d in rules])
        d = min(pairs.get((c, 0xa4, wrap), inf)+fee
                for (c, wrap), fee in fees.items())
        assert d >= 2
        if d < inf:
            allowed[p] = rules
    assert set(allowed) == {7, 21, 22, 23}
    terminal = [(p, x, y) for p, rules in allowed.items() for x, y, _ in rules
                if len(x) > 1 and x.endswith(y)]
    assert len(terminal) == 70
    for p, x, y in terminal:
        assert {e for e, a in units(y.decode(CODECS[p])).items() if a == x} == {26}
    return allowed


def controls():
    # Physical F and S prefixes for the exact reversed-queue checks
    # in the compiled verifier. These need no C or width assumptions.
    tests = [
        ('ط', '·”', 'd8 b7 a1', 'b7', 'a4a1b1'),
        ('ط·Â', '·', 'd8 b7 c2 b7', 'b7c382', 'c382a1a4'),
        ('ط·Â·Â', '·', 'd8 b7 c2 b7 c382 c2b7', 'c2b7c382', 'c382a1a4'),
    ]
    for f, h, words, first, last in tests:
        xs = [bytes.fromhex(w) for w in words.split()]
        assert len(xs) == len(f+h)
        assert all(x in units(c).values() for c, x in zip(f+h, xs))
        assert f.encode() == b''.join(xs[:len(f)])+bytes.fromhex(first)
        raw = f.encode()+b''.join(SHARED[c] for c in h)
        assert raw == b''.join(xs)+bytes.fromhex(last)


def verify(folder):
    table, words = folder/'catalogue', folder/'words'
    graph, prices_file, allowance_file = folder/'graph', folder/'prices', folder/'limits'
    binary = folder/'forward-76'
    controls()
    check_exterior()
    run(['g++', '-std=c++20', '-O2', 'forward_76.cpp', '-o', binary], check=True)
    pages = pages_and_checks(table, words)
    rows = []
    extended = defaultdict(int)
    counts = {'L': [3544, 1422], 'M': [8593, 3026],
              'Q': [62126, 12921], 'H': [17872, 3816]}
    for level, version in zip('LMQH', (5, 5, 6, 6)):
        cap = CEILINGS[level]
        assert capacity(version-1, level) <= cap < capacity(version, level)
        group = list(profiles(level, cap))
        rows.extend(group)
        count = [0, 0]
        for neutral, m, h, excess, d in exterior(level, cap):
            count[neutral] += 1
            key = m, h, excess
            extended[key] = max(extended[key], d)
        assert count == counts[level], (level, count)
        print(level, 'through', cap, 'profiles', len(group),
              'Byte ASCII', count[0], 'neutral', count[1], flush=True)
    extras = [(*key, d) for key, d in extended.items()]
    for p, rules in sorted(pages.items()):
        for edges in (contained, overflow):
            first = passes(rules, False, MAX_WORDS, None, edges_for=edges, states=STATES)
            inner = edges == contained
            expected = {22: 9} if inner else {7: 13, 21: 40, 22: 9, 23: 40}
            assert first == expected.get(p, inf)
            assert first >= 9
            prices, allowance = limits(rows, first, inner)
            more_prices, more_allowance = limits(extras, first, inner)
            assert all(w <= prices.get(k, 0) for k, w in more_prices.items())
            assert all(w <= allowance.get(k, 0) for k, w in more_allowance.items())
            if not prices:
                assert inner and p in (7, 21, 23)
                continue
            bound = max(prices.values()), max(prices)
            expected = (102, 31) if inner else (83, 20) if p in (21, 23) else (85, 24)
            assert bound == expected, (p, edges.__name__, bound)
            with prices_file.open('w') as out:
                print(*(prices.get(i, 0) for i in range(max(prices)+1)), file=out)
            with allowance_file.open('w') as out:
                for key, w in sorted(allowance.items()):
                    print(*key, w, file=out)
            nodes, roots = write_graph(rules, max(prices.values()), edges, graph)
            print(p, edges.__name__, 'nodes', nodes, 'roots', roots, flush=True)
            if not roots:
                assert p in (21, 23) and not inner
                continue
            assert p in (7, 22)
            result = check_output([binary, graph, prices_file, allowance_file, words,
                                   edges.__name__], text=True)
            assert not result.strip(), result[:500]
            print(p, edges.__name__, 'no aligned exit', flush=True)
    print('Verified forward lower bounds', {k: v+1 for k, v in CEILINGS.items()})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions for the proof replay')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as temp:
        verify(Path(temp))
