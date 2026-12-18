"""Version 10, three segments in the order C, S, UTF-8. See UTF8_76.md."""
from collections import defaultdict
from functools import cache
from heapq import heappop, heappush
from math import inf
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from larger import TMP, tables
from mappings import CODECS, HANZI, alphabet, clean, units
from optimize import HEADER, capacity
from pair_l import DOT, catalogue, checked_distances, reverse_seed
from reverse_hanzi import shared_tail
from round_price import LEADS, WORDS, passes

CEILINGS = {'L': 686, 'M': 574, 'Q': 504, 'H': 440}
STATES = 15
MAX_WORDS = 54
MIN_OVERFLOW = 17
SURVIVORS = {
    ('a1a7a1a4d08ec2a0d0', 'd08ec2a0d0a8c2b7', 2, 1, 43),
    ('a1a7a1a4c2aec2a0d0', 'c2aec2a0d0a8c2b7', 2, 1, 43),
}


def profiles(level, cap, kind='none'):
    """Include Byte ASCII or ASCII end segments at the largest possible allowance."""
    x, z = capacity(9, level)+1, capacity(10, level)
    headers = 3*12 + 2*HEADER[4][0] + HEADER[13][0]
    assert headers == 76
    data = cap-headers
    for m in range(1, data//8+1):
        for h in range(1, (data-8*m)//13+1):
            for b in range(2, (data-8*m-13*h)//8+1):
                n = m+2*h+b
                q = data-8*(m+b)-13*h
                assert n < 128 and n+3*q//10 < 256
                if q < {'none': 0, 'byte': 8, 'neutral': 18}[kind]:
                    continue
                for s in range((b+3)//4, b//2+1):
                    g = 8*n + 24*(m+h+s)
                    excess = h+b-s
                    v = 8*n+15*excess-4*x+3*z
                    if kind == 'neutral':
                        if g+q < x:
                            continue
                        bound = v+q+5*((q-18)//8)
                    else:
                        # The rounded expression is nondecreasing in a.
                        a = q//8 if kind == 'byte' else 0
                        if g+8*a < x:
                            continue
                        bound = v+13*a
                        if a <= 4:
                            bound = v+8*a-4*((g+8*a-x)%3)
                    reserve = 3*max(0, b-3*s)
                    d = min(excess, bound//15)-reserve
                    if d < 0:
                        continue
                    assert m <= MAX_WORDS
                    # The pass test checks this floor for overflow alone.
                    if m >= MIN_OVERFLOW:
                        yield m, h, b, s, excess-reserve, d


def check_endpoints():
    """Verify the per-segment accounting and equality in the endpoint lemma."""
    from emit import render, stream
    from guess import agrees
    from optimize import certify, solve
    from projection import floor

    for c in map(chr, range(128)):
        if clean(c):
            assert set(units(c)) == set(CODECS)
            assert set(units(c).values()) == {c.encode()}
    assert all(units(c).get(29) == x for c, x in HANZI.items())
    assert agrees(bytes(range(128)), -3)
    for n in range(1, 256):
        bodies = {1: (10*n+2)//3, 2: (11*n+1)//2, 4: 8*n, 8: 13*n, 13: 13*n}
        for mode, body in bodies.items():
            small, middle, _ = HEADER[mode]
            assert middle >= small
            if mode in (1, 2):
                assert small+body >= 18 and 3*body >= 10*n
                assert 4*small-3*middle+body <= 13*n
                continue
            # A declared plan uses ECI 29 for Hanzi, even if this particular
            # segment does not pay a new declaration. Convert its singleton.
            narrow = HEADER[4][0]+16 if mode == 13 and n == 1 else small+body
            for paid in (0, 12):
                delta = 12-paid
                cost = 4*(narrow+paid)-3*(middle+body+paid)+delta
                assert cost <= (8 if mode == 4 else 31)*n

    for left, right in [('123', ''), ('', '123'), ('123', '456')]:
        text = left+'ط'+right
        raw = text.encode(CODECS[24])
        plan = [(24, 4, bytes([0xd8]))]
        if left:
            plan.insert(0, (0, 1, left.encode()))
        if right:
            plan.append((24, 1, right.encode()))
        q = 24*(len(plan)-1)
        x, z = (solve(text, raw, k, False).bits for k in (0, 1))
        assert (x, z) == (32+q, 40+q)
        assert (x, z) == (floor(text, raw, 0), floor(text, raw, 1))
        assert 4*x-3*z == 8+q
        version, best, _ = certify(text, raw, 'L', False)
        assert version == 1 and best.bits == len(stream(1, plan)) == x
        render(text, raw, 'L', 1, plan)
        print('Endpoint equality', text, raw.hex(), 'X', x, 'Z', z, 'Q', q)

    # Also exercise mixed Byte and Numeric ends, with an unmarked
    # leading Byte segment and a final Byte segment retaining ECI 24.
    text = 'a123ط456z'
    raw = text.encode(CODECS[24])
    plan = [(0, 4, b'a'), (0, 1, b'123'), (24, 4, bytes([0xd8])),
            (24, 1, b'456'), (24, 4, b'z')]
    x, z = (solve(text, raw, k, False).bits for k in (0, 1))
    assert (x, z) == (floor(text, raw, 0), floor(text, raw, 1)) == (96, 104)
    q = 2*(20+24)
    assert 4*x-3*z <= 8+q and len(stream(1, plan)) == 32+q
    version, best, _ = certify(text, raw, 'L', False)
    assert version == 1 and best.bits == x
    render(text, raw, 'L', 1, plan)


def implicit_rule(page, x, y, root):
    """Reverse C spelling in a fully implicit base plan, ignoring guesses."""
    c = y.decode(CODECS[page])
    a = x[::-1]
    return a == units(c).get(root) or (len(a) == 2 and a in (units(c).get(20), HANZI.get(c)))


def budgets(rows):
    out = defaultdict(int)
    for m, h, b, s, excess, d in rows:
        least = (h-1)//2
        for e in range(2*h+1, excess-least+1):
            for t in range(least, excess-e+1):
                key = h, e, t
                out[key] = max(out[key], m+2*d)
    for (h, e, t), w in out.items():
        assert w <= out[h, e, (h-1)//2]
    return out


def cells(c, start):
    for i, lead in enumerate(LEADS, 12):
        if bytes((lead, c)) in WORDS:
            yield start, i
            yield 6, i
        if c == lead:
            yield i, 6
    if c == 0xa4:
        yield start, 1
        yield 6, 1
    yield from shared_tail(c)


def contained(c, wrap):
    assert not wrap
    if c in LEADS:
        yield 0, 6
    yield from cells(c, 0)


def overflow(c, wrap=False):
    assert not wrap
    # Reversed prefix of two- and three-byte UTF-8 words. Only the
    # first reversed word may be partial. Relax the E0 and ED constraints.
    if 0x80 <= c <= 0xbf:
        yield 0, 8
        yield 11, 10
        yield 8, 9
        yield 10, 9
    if 0xc2 <= c <= 0xef:
        yield 0, 11
        yield 8, 11
        if c >= 0xe0:
            yield 9, 11
        else:
            yield 10, 11
    yield from cells(c, 11)


def weighted_layers(rules, limit):
    """Sparse minimum cost matrices, indexed by a complete pass count."""
    moves = defaultdict(list)
    terminals = set()
    for x, y, d in rules:
        w = 1+2*d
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
        for i, j in overflow(c):
            put(layer[c], i, j, 0)
            if j == 2:
                put(layer[c], i, STATES, 0)
        for x, w in moves[c]:
            for i, j in paths(x):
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
def paths(x):
    arcs = set(overflow(x[0]))
    for c in x[1:]:
        arcs = {(i, j) for a, j in overflow(c) for i, k in arcs if k == a}
    return arcs


def write_graph(rules, limit, path):
    """Keep every feasible derivation, including nonminimal rule choices.

    One subproblem specifies pass depth, original byte, matrix endpoints
    and budget. Child budgets give each child all slack after reserving
    its siblings' minima. The C++ expansion enforces their joint budget.
    """
    moves, terminals, history = weighted_layers(rules, limit)
    nodes, sequence, bounds = {}, [], []

    @cache
    def read(n, c, i, j, cap):
        low = history[n][c][i][j]
        assert low <= cap
        leaves, productions = {}, {}
        if n == 0:
            if i < STATES:
                leaves[c.to_bytes(1, 'big'), 1] = 0
            else:
                for x, w in moves[c]:
                    if w <= cap and (i-STATES, j-STATES) in paths(x):
                        leaves[x, 0] = min(w, leaves.get((x, 0), inf))
        else:
            prev = history[n-1]
            for x, w in moves[c]:
                if w > cap:
                    continue

                def join(k, state, left, children):
                    if k == len(x):
                        if state == j:
                            sub = tuple(read(n-1, a, u, v, left+d)
                                        for a, u, v, d in children)
                            productions[sub] = min(productions.get(sub, inf), w)
                        return
                    for r, d in prev[x[k]].get(state, {}).items():
                        if d <= left and (k+1 < len(x) or r == j):
                            join(k+1, r, left-d, children+[(x[k], state, r, d)])

                join(0, i, cap-w, [])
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
        return index

    roots = set()
    for n, layer in enumerate(history):
        for c, w in terminals:
            for i in range(STATES):
                if layer[c].get(i, {}).get(i+STATES, inf) <= limit-w:
                    roots.add((w, read(n, c, i, i+STATES, limit-w)))
    read.cache_clear()
    with path.open('w') as out:
        print(len(nodes), len(roots), limit, file=out)
        for i, (leaves, productions) in enumerate(sequence):
            print(*bounds[i], len(leaves), len(productions), file=out)
            for row in leaves:
                print(*row, file=out)
            for w, sub in productions:
                print(w, len(sub), *sub, file=out)
        for w, node in sorted(roots):
            print(w, node, file=out)
    return len(nodes), len(roots)


def charge(c, x):
    native = len(x) == 2 and x in (units(c).get(20), HANZI.get(c))
    return len(x)-1-int(native)


def write_words(shared, path):
    # Each active residual is a UTF prefix with no four-byte lead.
    # C++ adds the UTF identity rules itself, including unassigned words.
    with path.open('w') as out:
        for x, y, d in shared:
            if min(x) < 128 or max(x) >= 240:
                continue
            if not any(a >= 192 and b >= 192 for a, b in zip(x, x[1:])):
                assert min(x) < 192
            print(30, x.hex(), y.hex(), d, file=out)
        for c, values in alphabet():
            if c.isascii():
                continue
            y = c.encode()
            assert charge(c, y) == len(y)-1
            for x in sorted(values-{y}):
                if min(x) >= 128 and max(x) < 240:
                    assert len(x) <= len(y)
                    print(26, x.hex(), y.hex(), charge(c, x), file=out)


def partial_words():
    # Independent of the compiled check, index exact overlap with a
    # shorter residual, including the transition to alignment.
    partial = defaultdict(set)
    for c, values in alphabet():
        if c.isascii():
            continue
        y = c.encode()
        for x in values-{y}:
            for i in range(1, len(y)):
                if (y[:i]+x).startswith(y):
                    partial[y[:i]].add((x, y))
    return partial


def minimum(root, kind, partial):
    """Dijkstra on exact UTF prefixes up to first alignment."""
    heap = [(0, root)]
    seen = set()
    while heap:
        cost, q = heappop(heap)
        if not q:
            return cost
        if q in seen:
            continue
        seen.add(q)
        k = 2 if q[0] < 224 else 3
        if len(q) < k:
            choices = partial[q]
        else:
            y = q[:k]
            choices = {(x, y) for x in units(y.decode()).values()}
        for x, y in choices:
            assert (q+x).startswith(y)
            r = (q+x)[len(y):]
            if r and (min(r) < 128 or max(r) >= 240):
                continue
            try:
                r.decode()
            except UnicodeDecodeError as error:
                if error.end != len(r) or error.reason != 'unexpected end of data':
                    continue
            extra = charge(y.decode(), x) if kind == 'd' else int(len(y) == 2)
            heappush(heap, (cost+extra, r))
    return inf


def finish(groups, survivors):
    # The two actual successes in the relaxed search serve as positive
    # controls for both directions. Each can align before charging width.
    assert survivors == SURVIVORS
    partial = partial_words()
    for q, u, h, ds, w in sorted(survivors):
        e = len(bytes.fromhex(q))
        root = bytes.fromhex(u)
        t = len(root)-(e-2*h)-h
        du = minimum(root, 'd', partial)
        twos = minimum(root, 'twos', partial)
        assert (e, h, t, ds, w, du, twos) == (9, 2, 1, 1, 43, 5, 13)
        print('Aligned UTF control', u, 'minimum d', du, 'minimum two-byte words', twos)
        for kind, rows in groups.items():
            for level, group in rows.items():
                possible = [(b, s) for m, n, b, s, excess, d in group
                            if n == h and excess >= e+t and d >= ds+du
                            and m+2*d >= w+2*(ds+du)]
                expected = {'none': [(36, 13), (35, 12), (34, 12),
                                     (33, 11), (32, 11), (30, 10)],
                            'byte': [(33, 11)], 'neutral': []}
                assert possible == (expected[kind] if level == 'L' else [])
                assert all(b > 4*s-2*twos for b, s in possible)


def verify(folder):
    table, words = folder/'catalogue', folder/'words'
    graph, limits, binary = folder/'graph', folder/'limits', folder/'utf8-76'
    check_endpoints()
    run(['g++', '-std=c++20', '-O3', 'utf8_76.cpp', '-o', binary], check=True)
    tables(table)
    shared, pages = catalogue(table)
    assert all(x[-1] != 0xa4 for x, y, _ in shared if y == DOT)
    assert not any(len(x) > len(y) and (x.endswith(y) or x.startswith(y)) for x, y, _ in shared)
    assert not any(len(x) < len(y) and y.endswith(x) for x, y, _ in shared)
    assert set(pages).isdisjoint(units('\ufeff'))
    write_words(shared, words)

    candidates = {}
    seed = reverse_seed(shared)
    for page, data in pages.items():
        rules = [(x[::-1], y, d) for x, y, d in data if min(x) >= 128]
        _, pairs = checked_distances([(x, y[0], d) for x, y, d in rules])
        if seed in pairs:
            candidates[page] = rules
            for root in (3, 26):
                subset = [(x, y[0], d) for x, y, d in rules if implicit_rule(page, x, y, root)]
                _, implicit = checked_distances(subset)
                assert seed not in implicit
    assert set(candidates) == {7, 21, 22, 23}
    print('No implicit reverse C page for Latin-1 or UTF-8')

    for level, version in zip('LMQH', (5, 5, 6, 6)):
        assert capacity(version-1, level) <= CEILINGS[level] < capacity(version, level)
    groups = {kind: {level: list(profiles(level, cap, kind)) for level, cap in CEILINGS.items()}
              for kind in ('none', 'byte', 'neutral')}
    rows = groups['none']
    maxima = {level: max(budgets(data).values()) for level, data in rows.items()}
    print('Maximum weights', maxima, flush=True)
    assert maxima == {'L': 59, 'M': 58, 'Q': 52, 'H': 54}
    all_limits = budgets(row for group in rows.values() for row in group)
    assert max(e for h, e, t in all_limits) == 25
    extra = budgets(row for kind in ('byte', 'neutral')
                    for group in groups[kind].values() for row in group)
    assert (len(extra), len(all_limits)) == (956, 1066)
    assert all(w <= all_limits.get(key, 0) for key, w in extra.items())
    print('ASCII budgets dominated', len(extra), 'of', len(all_limits), 'keys', flush=True)

    for page, rules in sorted(candidates.items()):
        assert passes(rules, False, MAX_WORDS, None, edges_for=contained,
                      states=STATES) == inf
        assert passes(rules, False, MIN_OVERFLOW-1, None, edges_for=overflow,
                      states=STATES) == inf
        if page == 22:
            assert {x[:-1] for x, y, _ in rules if len(x) > 1 and x.endswith(y)} == {b'\xa0'}
            assert all(160 in x for x, y, _ in rules if y == b'\xa0')
            assert all(160 not in y for x, y, _ in shared)
        allowed = {k: w for k, w in all_limits.items() if page != 22 or k[1] >= 2*k[0]+2}
        with limits.open('w') as out:
            for k, w in sorted(allowed.items()):
                print(*k, w, file=out)
        nodes, roots = write_graph(rules, max(allowed.values()), graph)
        print('Page', page, 'graph nodes', nodes, 'roots', roots, flush=True)
        assert bool(roots) == (page in (7, 22))
        if not roots:
            continue
        output = check_output([binary, graph, limits, words], text=True)
        survivors = {(q, u, int(h), int(d), int(w)) for line in output.splitlines()
                     for q, u, h, d, w in [line.split()]}
        print('Page', page, 'survivors', len(survivors), flush=True)
        if page == 22:
            finish(groups, survivors)
        else:
            assert not survivors
    print('Verified C S UTF-8 lower bounds', {k: v+1 for k, v in CEILINGS.items()})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions for the proof replay')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as temp:
        verify(Path(temp))
