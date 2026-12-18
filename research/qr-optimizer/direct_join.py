"""All-length join bound and sharp prices with two d. See DIRECT_JOIN.md."""
from collections import defaultdict
from math import inf
from pathlib import Path

from cuts import factors, proofs
from direct_price import TARGETS, check_language, prefix, prefix_rules, remaining, seeds
from direct_witness import example
from emit import render, stream
from fourth_join import joins
from larger import TMP, tables
from mappings import SHARED, units
from nojoin38 import DOT, inventory, word
from optimize import HEADER, band_of, certify, solve
from pair_l import catalogue, checked_distances
from projection import floor
from round_price import arcs

MASK = 1 << 22
LETTERS = (0, *range(128, 256))
BODY = bytes.fromhex(
    'a4a1aea1c1a4a1aea1d1a4a1aea1e1a4a1aea1f1a4a1aea1b8a4a1aea1c8'
    'a4a1aea1d8a4a1aea1e8a4a1aea1f8a4a1aea1bca4a1aea1cca4a1aea1dc'
    'a4a1a1a1eca4a1a1a7a4a1a1c3a1a1d3a1a1e3a1b0a1c0b1c1c1d19f')


def moves_for(rules, signed):
    roots = set()
    moves = {(b'\0', 0, 0, 0)}
    for r in rules:
        if len(r.x) > 1 and r.x.endswith(r.y):
            assert len(r.x) == 2 and r.d == 1 and not r.v & MASK
            roots.add(r.x[0])
        if r.d > 1:
            continue
        assert len(r.x) <= 2 and r.x[0] >= 128
        x = bytes(b if b >= 128 else 0 for b in r.x)
        fee = 1 if r.v & MASK else -1
        moves.add((x, r.y[0], r.d, fee if signed else 0))
    assert roots == {0xc2, 0xd0, 0xd1}
    return roots, sorted(moves)


def lower(row, key, value):
    if value < row.get(key, inf):
        row[key] = value


def initial(edges, n, split, moves):
    # The split between untouched and substituted letters occurs immediately
    # after the last untouched letter. The copies use indices 0 and n.
    table = defaultdict(dict)
    accept = 6 if split else 2
    for c in LETTERS:
        for i, j in edges(c, split):
            table[c][i, j, 0] = 0
            if j == accept:
                table[c][i, n, 0] = 0
    for x, y, d, fee in moves:
        paths = set(edges(x[0], split))
        for a in x[1:]:
            paths = {(i, k) for i, j in paths for l, k in edges(a, split) if j == l}
        for i, j in paths:
            lower(table[y], (n+i, n+j, d), fee)
    return table


def advance(table, moves):
    # Construct one synchronized layer, indexing by the middle endpoint.
    index = defaultdict(list)
    for a, row in table.items():
        for (i, j, d), v in row.items():
            index[a, i].append((j, d, v))
    out = defaultdict(dict)
    for x, y, e, w in moves:
        for (i, j, d), cost in table[x[0]].items():
            if e+d > 1:
                continue
            if len(x) == 1:
                lower(out[y], (i, j, d+e), cost+w)
            else:
                for k, f, val in index[x[1], j]:
                    if d+e+f <= 1:
                        lower(out[y], (i, k, d+e+f), cost+w+val)
    return out


def check_step(left, right, moves):
    # Check the local lower-bound inequalities independently of advance().
    # For a proof only this direction is required. In particular we may
    # use the last lower table on BOTH sides to certify the infinite tail.
    for x, y, e, w in moves:
        row = right[y]
        if len(x) == 1:
            for (i, j, d), price in left[x[0]].items():
                if d+e <= 1:
                    assert row[i, j, d+e] <= price+w
        else:
            for (a, b, f), p in left[x[1]].items():
                if e+f > 1:
                    continue
                for (i, j, d), cost in left[x[0]].items():
                    if j == a and e+f+d <= 1:
                        assert row[i, b, d+e+f] <= cost+p+w


def all_lengths(rules, split):
    edges, n, last = (remaining, 12, 55) if split else (arcs, 7, 22)
    roots, moves = moves_for(rules, split)
    table = initial(edges, n, split, moves)
    best = inf
    for depth in range(1, last+1):
        # Subtract one for the non-identity terminal and one for the first
        # possible block of identities. In the intact case test reachability.
        value = min((v-2 for c in roots for (i, j, _), v in table[c].items()
                     if j == i+n), default=inf)
        best = min(best, value)
        if depth < last:
            nxt = advance(table, moves)
            check_step(table, nxt, moves)
            table = nxt
    check_step(table, table, moves)
    assert best == (89 if split else inf)
    print('Other split' if split else 'Intact', 'layers', last,
          'induction holds, join floor', best, flush=True)


def two_queues(rules):
    # Forward closure with exact bytes. No low byte can enter from these
    # queues. The independent adjacent-pair test only prunes impossible paths.
    by_first = defaultdict(list)
    for r in rules:
        by_first[r.x[0]].append(r)
    single, pair = checked_distances([(r.x, r.y[0], r.d) for r in rules])

    def possible(q, d):
        if d > 2 or any(d+single[a] > 2 for a in q):
            return False
        if len(q) < 2:
            return True
        return (d+pair.get((q[-1], q[0], True), inf) <= 2 and
                all(d+pair.get((a, b, False), inf) <= 2 for a, b in zip(q, q[1:])))

    prev = defaultdict(list)
    seen = {(q, 0) for q in TARGETS}
    todo = list(seen)
    while todo:
        q, d = todo.pop()
        if not q:
            assert d == 2
            continue
        assert min(q) >= 128
        for r in by_first[q[0]]:
            if not (q+r.y).startswith(r.x):
                continue
            z, paid = (q+r.y)[len(r.x):], d+r.d
            if not possible(z, paid):
                continue
            prev[z, paid].append((q, d, r))
            if (z, paid) not in seen:
                seen.add((z, paid))
                todo.append((z, paid))
    assert len(seen) == 10147 and sum(map(len, prev.values())) == 17477
    print('Forward closure', len(seen), 'states and', sum(map(len, prev.values())), 'edges')

    # Inverse traversal until no state improves. An earlier arrival with
    # fewer or equal joins at the same intersection dominates any later one.
    front = {(b'', 2, 0): 0}
    best = front.copy()
    found = defaultdict(list)
    m = 0
    while front:
        m += 1
        nxt = {}
        for (z, paid, mask), u in front.items():
            for q, d, r in prev[z, paid]:
                key = q, d, mask & r.v or r.v
                used = u+bool(mask & r.v)
                if used < best.get(key, inf):
                    best[key] = nxt[key] = used
        for (q, d, mask), u in nxt.items():
            if not d and q in TARGETS:
                found[q].append((m, u, mask))
        front = nxt
    for q, first in zip(TARGETS, (46, 44), strict=True):
        assert found[q] == [(87, first, MASK), (88, first-1, MASK)]
        print(q.hex(), 'C length, joins and incoming mask', found[q])
    print('No further improvements at depth', m, flush=True)
    return found


def prices(found):
    # Undo the two S cells after the dot. Enumerate ALL eligible base words,
    # with no d cap in S. Last A1 is consumed from the dot itself.
    starts = defaultdict(set)
    for q, hits in found.items():
        first, = [c for c, y in SHARED.items() if y == q[1:3]]
        assert seeds(q, True) == {x+y for x in units('·').values()
                                  for y in units(first).values()}
        for x in set(units('·').values()):
            for y in set(units(first).values()):
                cells = (word('·', x, DOT), word(first, y, q[1:3]), word('”', b'\xa1', q[3:]))
                z = x+y
                for r in cells:
                    assert (z+r.y).startswith(r.x)
                    z = (z+r.y)[len(r.x):]
                assert z == q
                for m, u, mask in hits:
                    for r in cells[::-1]:
                        u += bool(mask & r.v)
                        mask = mask & r.v or r.v
                    starts[m, u].add(x+y)
    assert min(u for m, u in starts) == 43 and min(u for m, u in starts if m == 87) == 44
    cheap = bytes.fromhex('b7a1')
    roots = starts[88, 43]
    assert roots == starts[87, 44] and len(roots) == 14
    assert bytes.fromhex('b7a1ae') in roots and cheap not in roots
    assert cheap in starts[88, 44] and cheap in starts[87, 45]
    # With 44 joins, 87 words need the same expensive prefixes as
    # 43 joins at 88. With 88 or more, apply the unrestricted bound.
    grammar = prefix_rules(True)
    all_roots = set.union(*starts.values())
    assert len(all_roots) == 30
    for b, before in enumerate((94, 104, 106)):
        assert not prefix(grammar, all_roots, before-1, b)
        assert not prefix(grammar, roots, before+20, b)
        rest = 24+HEADER[13][b]+39+HEADER[4][b]
        row = before+21+rest+88*8, before+rest+88*8, before+rest+87*8
        assert row == ((910, 889, 881), (930, 909, 901), (934, 913, 905))[b]
        print('Band', b, 'sharp at 43, 44, 45 joins', row, flush=True)


def instance(cap):
    if cap == 45:
        text, raw, parts, _ = example()
        m = 87
    else:
        extra = cap == 43
        second = 'ˇĄ'+('ˇ' if extra else '')
        third = ('‘' if extra else '')+'·‘”'
        text = '”±'+second+third+BODY.decode('cp1251')
        parts = [(29, 13, bytes.fromhex('a1b1a1c0')),
                 (4, 4, b''.join(units(c)[4] for c in second)),
                 (30, 13, b''.join(SHARED[c] for c in third)),
                 (22, 4, BODY)]
        raw = b''.join(y for _, _, y in parts)
        m = 88
    return text, raw, parts, m


def witness(cap):
    text, raw, parts, m = instance(cap)
    suffix = [DOT, SHARED['‘'], SHARED['”']]+[bytes([b]) for b in raw[-m:]]
    patterns = {tuple(word(c, x, y) for c, (x, _), y in
                      zip(text[-m-3:], line[-m-3:], suffix, strict=True))
                for _, line in factors(text, raw, False)}
    path, = patterns
    assert joins(path) == cap and sum(r.d for r in path[3:]) == 2
    q = bytes.fromhex('b7a1ae' if cap == 43 else 'b7a1')
    assert raw.endswith(b''.join(r.x for r in path))
    for i, r in enumerate(path):
        if i == 3:
            assert q == TARGETS[1]
        assert q and (q+r.y).startswith(r.x)
        q = (q+r.y)[len(r.x):]
    assert not q
    print('Joins', cap, 'C words', m, 'scalars', len(text), 'bytes', len(raw))
    print('Raw', raw.hex())
    out = Path('out/direct-join')
    out.mkdir(parents=True, exist_ok=True)
    expected = {43: (910, 930, 934), 44: (889, 909, 913), 45: (881, 901, 905)}[cap]
    strict = tuple(solve(text, raw, b, False).bits for b in range(3))
    assert strict == tuple(row['bits'] for row in proofs(text, raw, False))
    assert expected == tuple(row['bits'] for row in proofs(text, raw, True))
    for b, v in enumerate((7, 10, 27)):
        plan = solve(text, raw, b)
        assert tuple(parts) == plan.segments
        assert floor(text, raw, b) == len(stream(v, parts)) == plan.bits == expected[b]
        png = render(text, raw, 'L', v, parts)
        (out/f'{cap}-v{v}-L.png').write_bytes(png)
    print('Verified at 7-L, 10-L, 27-L, expanded', expected, 'strict', strict)
    for level in 'LMQH':
        u, base, before = certify(text, raw, level, False)
        v, plan, after = certify(text, raw, level, True)
        assert base.bits == strict[band_of(u)] and plan.bits == expected[band_of(v)]
        assert u > v
        (out/f'{cap}-{level}-strict.png').write_bytes(before)
        (out/f'{cap}-{level}-expanded.png').write_bytes(after)
        print('Verified minimum', level, u, 'to', v, flush=True)


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'direct-join-words.txt'
    tables(path)
    _, pages = catalogue(path)
    _, rules = inventory()
    assert {(r.x, r.y, r.d) for r in rules} == set(pages[22])
    check_language()
    all_lengths(rules, False)
    all_lengths(rules, True)
    prices(two_queues(rules))
    for cap in (43, 44, 45):
        witness(cap)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
