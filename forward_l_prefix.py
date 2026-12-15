"""Verify the 10-L U S G C bound when S starts before a dot.

Run with PYTHONPATH=.deps:. python3 -B forward_l_prefix.py.
"""
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from forward_l import X, Z, compile_checker, witness
from forward_l_any import compile_any
from forward_l_repeat import inventory_repeat
from forward_swap import export
from larger import TMP, tables
from mappings import HANZI, SHARED
from pair_l import DOT, catalogue, predecessors

Y = 683


def profiles():
    implicit, rows = 0, []
    for b in range(10, (Y-104)//8+1):
        for s in range((b+3)//4, b//2+1):
            for g in range(2, (Y-104-8*b)//13):
                for m in range(1, (Y-104-8*b-13*(g+1))//8+1):
                    a = Y-104-8*(b+m)-13*(g+1)
                    n, t = b+2+2*g+m, s+1+g+m
                    assert a >= 0 and n+3*a//10 < 256
                    # All high bytes including aligned ends.
                    if 8*n+24*t+(a if a >= 8 else 0) >= X:
                        direct = 8*n+12*t+n-t+20*(3*a//10)
                        runs = 8*n+24*min(t, 2*(n-t)+1)+a
                        implicit = max(implicit, min(direct, runs))
                    # Active U. Include high bytes on both ends in m.
                    if b > 3*s:
                        continue
                    w = (a+12*(b > 2*s)) if a >= 8 else 0
                    budget = 8*n+24*t+w-X
                    if budget >= 0 and 8*n+15*(n-t-1)+w >= 4*X-3*Z:
                        rows.append((b, s, g, m, b-s+1+g, budget))
    assert implicit == 1511 < X
    assert len(rows) == 1849
    assert tuple(map(max, zip(*rows))) == (32, 16, 25, 45, 31, 175)
    print('Through', Y, 'implicit ceiling', implicit, 'active profiles', len(rows), flush=True)


def thresholds(table):
    shared, _ = catalogue(table)
    predecessors(shared)
    assert all(HANZI[c] == y for c, y in SHARED.items() if c != '·')
    assert all(not x.startswith(y) and not x.endswith(y)
               for x, y, _ in shared if len(x) > len(y))
    assert all(x != y for x, y, _ in shared if y == DOT)
    assert {y[len(x):] for x, y, _ in shared if x != y and y.startswith(x)} == {b'\xae', b'\xb1'}
    assert all(x[0] not in {174, 177} for x, _, _ in shared)

    u, s = defaultdict(list), defaultdict(list)
    with table.open() as source:
        for line in source:
            old, new, page, _, mask, hit = line.split()
            if page not in {'26', '30'}:
                continue
            x, y = bytes.fromhex(old), bytes.fromhex(new)
            if min(x) < 128:
                continue
            if page == '26':
                assert len(x) <= len(y)
                u[x[0]].append((x, y))
            else:
                assert int(hit) == (y == DOT)
                if int(mask) == 1 << 29:
                    c = y.decode('euc_kr')
                    assert (HANZI.get(c) == x) == (161 <= x[0] <= 164 or 176 <= x[0] <= 250)
                s[x[0]].append((x, y))

    def step(q, edges):
        choices = edges[q[0]] if q else (p for row in edges.values() for p in row)
        for x, y in choices:
            z = q+y
            if z.startswith(x) and len(z) > len(x):
                yield z[len(x):], y

    def no_dot(seeds, expected):
        # Start on a non-dot, then close all unmarked S steps.
        reached = {r for q in seeds for r, y in step(q, s) if y != DOT}
        todo = list(reached)
        assert len(todo) == expected
        while todo:
            for r, y in step(todo.pop(), s):
                assert y != DOT
                if r not in reached:
                    reached.add(r)
                    todo.append(r)
        assert len(reached) == expected

    short = [set() for _ in range(10)]
    short[0].add(b'')
    for b, layer in enumerate(short):
        for q in layer:
            for r, y in step(q, u):
                if b+len(y) < len(short):
                    short[b+len(y)].add(r)
    counts = list(map(len, short))
    assert counts == [1, 0, 6, 3, 17, 30, 140, 220, 553, 1478]
    no_dot(set().union(*short[1:]), 131)
    seen, todo = {b''}, [b'']
    while todo:
        for r, _ in step(todo.pop(), u):
            if len(r) <= 4 and r not in seen:
                seen.add(r)
                todo.append(r)
    seen.remove(b'')
    sizes = Counter(map(len, seen))
    assert sizes == {1: 9, 2: 34, 3: 262, 4: 2004}
    no_dot(seen, 162)
    print('U bytes through 9', counts, 'S closure 131', flush=True)
    print('U leads through 4', [sizes[i] for i in range(1, 5)], 'S closure 162', flush=True)


def compile_prefix(folder):
    src = Path('forward_l_any.cpp').read_text()

    def section(start, end):
        assert src.count(start) == src.count(end) == 1
        return src[src.index(start):src.index(end)]

    (folder/'prefix_base.inc').write_text(src[:src.index('void makeCaps(')])
    (folder/'prefix_pre.inc').write_text(section('void pairSet(){', '// Only a prefix'))
    prices = section('bool allowed(const State&', 'void searchG(')
    start = prices.index('    auto& a=prior[')
    end = prices.index('}\n\nbool possible(')
    # Keep the existing G and C tests, switch only the U offset test.
    prices = prices[:start]+'    return fits(k,v,t,f);\n'+prices[end:]
    (folder/'prefix_price.inc').write_text(prices)
    binary = folder/'prefix'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, '-I', '.', 'forward_l_prefix.cpp', '-o', binary], check=True)
    return binary


def verify(folder):
    witness()
    profiles()
    table, pairs, prices, caps = (folder/name for name in ('catalogue', 'pairs', 'prices', 'caps'))
    tables(table)
    pages = inventory_repeat(table)
    thresholds(table)
    export(pages, pairs, prices)
    compile_checker(folder)
    generator = compile_any(folder)
    with table.open() as source:
        run([generator, pairs, caps], stdin=source, check=True)
    binary = compile_prefix(folder)
    total = [0]*7
    print('U range part parts U-states first-S other-unmarked-S dots G-states parses accepted seconds',
          flush=True)
    for lo, hi, parts in ((10, 20, 1), (21, 32, 8)):
        for part in range(parts):
            start = perf_counter()
            args = [binary, pairs, caps, prices, *map(str, (lo, hi, part, parts))]
            with table.open() as source:
                row = list(map(int, check_output(args, stdin=source, text=True).split()))
            assert len(row) == 7 and row[-1] == 0
            if lo == 10:
                assert row == [161605, 54235, 1554, 22976, 7554402, 55785, 0]
            if lo == 21 and part == 0:
                assert row == [4949505, 1899670, 50227, 537447, 535288, 28, 0]
            total = [a+b for a, b in zip(total, row)]
            print(lo, hi, part, parts, *row, round(perf_counter()-start, 2), flush=True)
    print('Totals', *total, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        verify(Path(directory))
