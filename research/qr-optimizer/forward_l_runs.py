"""Three or more declared Hanzi runs between UTF-8 and a single-byte page.

See FORWARD_L_RUNS.md. Run with PYTHONPATH=.deps:. python3 -B forward_l_runs.py.
"""
from collections import defaultdict
from functools import cache
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from cuts import factors
from forward_l import X, Z, compile_checker, witness
from forward_l_any import compile_any
from forward_l_repeat import inventory_repeat
from forward_swap import export
from larger import TMP, tables
from mappings import CODECS, HANZI, SHARED, clean, units
from optimize import HEADER
from pair_l import DOT, catalogue, predecessors
from v10_681 import example

Y = 685


def ascii_price(a):
    return 8*(a//8) if a < 18 else a


@cache
def opening_loss(active, m, pay):
    """Least saving in the all-Byte copy from the omitted U identities.

    The omitted C identities are singletons. Of m counted C words at
    least one belongs to the active C run. If h bytes from U were
    moved into m, these represent at most h//2 non-ASCII scalars.
    """
    losses = []
    for h in range(m):
        if h == 1 or (not active and h == 0 and not pay):
            continue
        for scalar in range((h+3)//4, h//2+1):
            losses.append(24*(h-scalar))
    bound = 24 if not active and not pay else 0
    assert all(loss >= bound for loss in losses)
    assert not losses or min(losses) == bound
    return bound


def profiles():
    assert (X, Z) == (1857, 2192)
    headers = 5*12+2*HEADER[4][0]+3*HEADER[13][0]
    assert headers == 132 and Y-headers == 657-104
    for mode in (1, 2, 4):
        for n in range(1, 256):
            data = {1: (10*n+2)//3, 2: (11*n+1)//2, 4: 8*n}[mode]
            assert 3*data >= 10*n and 18 <= HEADER[mode][0]+data <= 20*n
    for i in range(128):
        c = chr(i)
        if clean(c):
            assert set(units(c)) == set(CODECS) and set(units(c).values()) == {c.encode()}

    implicit, rows = 0, []
    ceiling = defaultdict(int)
    for b in range((Y-headers)//8+1):
        for s in range((b+3)//4, b//2+1):
            for n in range(3, (Y-headers-8*b)//13+1):
                for m in range(1, (Y-headers-8*b-13*n)//8+1):
                    a = Y-headers-8*(b+m)-13*n
                    size, t = b+2*n+m, s+n+m
                    assert a >= 0 and size+3*a//10 < 256
                    base = 8*size+24*t
                    # First count every high scalar, including both ends.
                    if (b or a >= 8) and base+(a if a >= 8 else 0) >= X:
                        direct = 8*size+12*t+(size-t)+20*(3*a//10)
                        runs = 8*size+24*min(t, 2*(size-t)+1)+a
                        implicit = max(implicit, min(direct, runs))
                    # Now b,s are active and m contains omitted high bytes.
                    if b > 3*s:
                        continue
                    pay = ascii_price(a)
                    if not b and n in (26, 27):
                        if pay:
                            ceiling[n, 'ASCII'] = max(ceiling[n, 'ASCII'], base+pay)
                        if m >= 3:
                            ceiling[n, 'high'] = max(ceiling[n, 'high'], base+pay-24)
                    if base+pay-opening_loss(bool(b), m, bool(pay)) < X:
                        continue
                    w = pay+12*(not b or b > 2*s) if pay else 0
                    budget = base+w-X
                    if budget >= 0 and w+8*size+15*(size-t-1) >= 4*X-3*Z:
                        rows.append((b, s, n, m, b-s+n, budget))
    assert implicit == 1451 < X
    assert len(rows) == 286 and sum(not r[0] for r in rows) == 38
    assert tuple(map(max, zip(*rows))) == (16, 8, 25, 40, 26, 123)
    for n, value in ((26, 1848), (27, 1856)):
        assert ceiling[n, 'ASCII'] == ceiling[n, 'high'] == value < X
        print('Aligned U at', n, 'cells, ASCII or high, narrow ceiling', value, flush=True)
    print('Through', Y, 'implicit ceiling', implicit, 'active profiles', len(rows), flush=True)


def alphabet(table):
    pages = inventory_repeat(table)
    shared, _ = catalogue(table)
    predecessors(shared)
    assert all(HANZI[c] == y for c, y in SHARED.items() if c != '·')
    assert all(not y.startswith(x) for x, y, _ in shared if y == DOT)
    first, negative, ahead = set(), set(), set()
    with table.open() as source:
        for row in source:
            a, b, page, mode, mask, _ = row.split()
            x, y, mask = bytes.fromhex(a), bytes.fromhex(b), int(mask)
            if mode == '13':
                first.add(y[0])
                assert min(y) >= 161 and max(y) <= 254
                if x != y and x.startswith(y):
                    negative.add((a, b))
                if y.startswith(x):
                    assert not mask & (1 << 26)
                    if x != y:
                        ahead.add((a, b))
                if mask == 1 << 29:
                    c = y.decode('euc_kr' if page == '30' else CODECS[29])
                    assert (HANZI.get(c) == x) == (161 <= x[0] <= 164 or 176 <= x[0] <= 250)
            if page == '26':
                assert len(x) <= len(y) and 128 <= y[-1] < 192
                assert (mask == 1 << 26) if x == y else not mask & (1 << 26)
    assert negative == {('e7bc82', 'e7bc')} and 0x82 not in first
    assert ahead == {('a1', 'a1a6'), ('a1', 'a1ae'), ('a1', 'a1b1')}
    print('Three positive Hanzi departures, one impossible negative departure', flush=True)
    return pages


def compile_runs(folder):
    src = Path('forward_l_any.cpp').read_text()
    (folder/'runs_base.inc').write_text(src[:src.index('void makeCaps(')])
    (folder/'runs_price.inc').write_text(src[src.index('bool possible('):src.index('void searchG(')])
    binary = folder/'runs'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, '-I', '.', 'forward_l_runs.cpp', '-o', binary], check=True)
    return binary


def verify(folder):
    witness()
    profiles()
    table, pairs, prices, caps, control = (folder/name for name in
            ('catalogue', 'pairs', 'prices', 'caps', 'control'))
    tables(table)
    export(alphabet(table), pairs, prices)
    text, raw = example('L')
    ((_, path),) = factors(text, raw, False)
    with control.open('w') as out:
        for i, (x, _) in enumerate(path[:30]):
            print(x.hex(), raw[2*i:2*i+2].hex(), file=out)
    compile_checker(folder)
    generator = compile_any(folder)
    with table.open() as source:
        run([generator, pairs, caps], stdin=source, check=True)
    binary = compile_runs(folder)
    start = perf_counter()
    with table.open() as source:
        row = list(map(int, check_output([binary, pairs, caps, prices, control],
                                         stdin=source, text=True).split()))
    assert len(row) == 5 and row[0] == 1703757 and row[-1] == 0
    print('U states, before dot, after dot, C parses, accepted')
    print(*row)
    print('Traversal seconds', round(perf_counter()-start, 2))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        verify(Path(directory))
