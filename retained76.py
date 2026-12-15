"""Weighted lower bound for a retained reverse F S C interval. See RETAINED76.md."""
from heapq import heappop, heappush
from math import inf
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

import utf8_76
from larger import TMP, tables
from mappings import alphabet, units
from pair_l import catalogue, checked_distances, reverse_seed
from round_price import passes
from utf8_76 import (MAX_WORDS, STATES, charge, contained, partial_words,
                     write_graph, write_words)

MAX_LEAD = 31
LIMIT = 59


def crossings(words):
    """Represent a final crossing by an ordinary last overlap, with one byte trimmed."""
    cuts = set()
    for c, choices in alphabet():
        if c.isascii():
            continue
        y = c.encode()
        if len(y) >= 4:
            assert choices == {y}
        for x in choices:
            if len(y) >= len(x)+2:
                assert len(y) == 3 and len(x) == 1
                if x == y[1:2]:
                    cuts.add((x, y))
    assert {(x.hex(), y.hex()) for x, y in cuts} == {
        ('b8', 'e0b898'), ('b9', 'e1b997'), ('ba', 'e1ba83'), ('bd', 'efbdbd')}
    with words.open('a') as out:
        for x, y in sorted(cuts):
            print(26, x.hex(), y[:2].hex(), 0, file=out)
    print('Terminal crossings', len(cuts))
    return {y[:1] for x, y in cuts}


def tail(root, partial, cuts):
    """Minimum of number of F words plus twice their non-native excess."""
    heap = [(0, root)]
    seen = set()
    while heap:
        weight, q = heappop(heap)
        if not q:
            return weight
        if q in seen:
            continue
        seen.add(q)
        if q in cuts:
            heappush(heap, (weight + 1, b''))
        size = 2 if q[0] < 224 else 3
        if len(q) < size:
            choices = partial[q]
        else:
            y = q[:size]
            choices = {(x, y) for x in units(y.decode()).values()}
        for x, y in choices:
            assert (q+x).startswith(y)
            r = (q+x)[len(y):]
            if r and (min(r) < 128 or max(r) >= 240):
                continue
            try:
                r.decode()
            except UnicodeDecodeError as exc:
                if exc.end != len(r) or exc.reason != 'unexpected end of data':
                    continue
            heappush(heap, (weight+1+2*charge(y.decode(), x), r))
    return inf


def max_lead(path):
    """Maximize total leaf bytes for each exact weight, including root charges."""
    with path.open() as stream:
        size, roots, cap = map(int, next(stream).split())
        reach = []
        for i in range(size):
            lo, hi, leaves, rules = map(int, next(stream).split())
            lengths = {}
            for _ in range(leaves):
                w, _, data = next(stream).split()
                w = int(w)
                lengths[w] = max(lengths.get(w, 0), len(data)//2)
            for _ in range(rules):
                w, arity, *children = map(int, next(stream).split())
                assert len(children) == arity
                row = {w: 0}
                for child in children:
                    assert 0 <= child < i
                    nxt = {}
                    for a, u in row.items():
                        for b, v in reach[child].items():
                            if a+b <= hi:
                                nxt[a+b] = max(nxt.get(a+b, 0), u+v)
                    row = nxt
                for cost, n in row.items():
                    lengths[cost] = max(lengths.get(cost, 0), n)
            assert min(lengths) == lo
            reach.append(lengths)
        bound = 0
        for _ in range(roots):
            w, node = map(int, next(stream).split())
            for cost, n in reach[node].items():
                if cost + w <= cap:
                    bound = max(bound, n)
        return bound


def verify(folder):
    binary, words, graph, limits, table = (folder/a for a in
                                          ('solver', 'words', 'graph', 'limits', 'table'))
    source = Path(utf8_76.__file__).resolve().with_name('utf8_76.cpp')
    run(['g++', '-O3', '-std=c++20', source, '-o', binary], check=True)
    tables(table)
    shared, pages = catalogue(table)
    write_words(shared, words)
    cuts = crossings(words)
    seed = reverse_seed(shared)
    with limits.open('w') as out:
        for e in range(3, MAX_LEAD+1):
            for h in range(1, (e+1)//2):
                for t in range((h-1)//2, 2*h+1):
                    print(h, e, t, LIMIT, file=out)
    assert MAX_WORDS == 54
    survivors = []
    used = []
    for page, data in pages.items():
        rules = [(x[::-1], y, d) for x, y, d in data if min(x) >= 128]
        _, pairs = checked_distances([(x, y[0], d) for x, y, d in rules])
        if seed not in pairs:
            continue
        assert pairs[seed] >= 5
        used.append(page)
        assert passes(rules, False, MAX_WORDS, None,
                      edges_for=contained, states=STATES) == inf
        nodes, roots = write_graph(rules, LIMIT, graph)
        assert max_lead(graph) == {7: 14, 21: 0, 22: 19, 23: 0}[page] <= MAX_LEAD
        print('ECI', page, 'nodes', nodes, 'roots', roots, flush=True)
        if not roots:
            continue
        output = check_output([binary, graph, limits, words], text=True)
        for line in output.splitlines():
            q, u, h, ds, w = line.split()
            survivors.append((page, q, u, int(h), int(ds), int(w)))
    assert used == [7, 21, 22, 23]
    assert len(survivors) == 9 and {u[0] for u in survivors} == {22}
    partial = partial_words()
    for page, q, u, h, ds, w in sorted(survivors):
        final = tail(bytes.fromhex(u), partial, cuts)
        price = w + 2*ds + final
        print(page, q, u, h, w, ds, final, price)
        assert price > LIMIT + 1
    print('Surviving prefixes', len(survivors), 'retained weight at least', LIMIT+2)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        verify(Path(folder))
