"""Version 10-L with ordinary Hanzi before shared Hanzi. See FORWARD_L_UGSC.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from forward_l import X, Z, compile_checker, witness
from forward_l_any import compile_any
from forward_l_runs import alphabet, ascii_price, opening_loss
from forward_swap import export
from larger import TMP, tables
from mappings import CODECS, clean, units
from optimize import HEADER

Y = 680
PARTS = 23


def profiles():
    assert (X, Z) == (1857, 2192)
    headers = 4*12+2*HEADER[4][0]+2*HEADER[13][0]
    assert headers == 104
    for mode in (1, 2, 4):
        for n in range(1, 256):
            data = {1: (10*n+2)//3, 2: (11*n+1)//2, 4: 8*n}[mode]
            assert 3*data >= 10*n and 18 <= HEADER[mode][0]+data <= 20*n
    for i in range(128):
        c = chr(i)
        if clean(c):
            assert set(units(c)) == set(CODECS) and set(units(c).values()) == {c.encode()}

    implicit, rows = 0, []
    for b in range((Y-headers)//8+1):
        for s in range((b+3)//4, b//2+1):
            for n in range(2, (Y-headers-8*b)//13+1):
                for m in range(9, (Y-headers-8*b-13*n)//8+1):
                    a = Y-headers-8*(b+m)-13*n
                    size, t = b+2*n+m, s+n+m
                    assert a >= 0 and size+3*a//10 < 256
                    base = 8*size+24*t
                    if (b or a >= 8) and base+(a if a >= 8 else 0) >= X:
                        direct = 8*size+12*t+(size-t)+20*(3*a//10)
                        runs = 8*size+24*min(t, 2*(size-t)+1)+a
                        implicit = max(implicit, min(direct, runs))
                    if b > 3*s:
                        continue
                    pay = ascii_price(a)
                    if base+pay-opening_loss(bool(b), m, bool(pay)) < X:
                        continue
                    w = pay+12*(not b or b > 2*s) if pay else 0
                    budget = base+w-X
                    loss = 5 if m == 9 else 4 if m <= 14 else 3
                    if budget >= 0 and w+8*size+15*(size-t-loss) >= 4*X-3*Z:
                        rows.append((b, s, n, m, b-s+n, budget))
    assert implicit == 1600 < X
    assert len(rows) == 1605 and sum(not r[0] for r in rows) == 95
    assert tuple(map(max, zip(*rows))) == (30, 15, 33, 42, 34, 215)
    print('Through', Y, 'implicit ceiling', implicit, 'active profiles', len(rows), flush=True)


def controls(table):
    # A real U G S prefix. Its final A1 A4 survives. This is a local
    # control and makes no feasibility claim about the remaining C.
    moves = set()
    with table.open() as f:
        for row in f:
            x, y, page, mode, _, _ = row.split()
            if (page, mode) in (('26', '4'), ('29', '13'), ('30', '13')):
                moves.add((x, y, page))
    q = b''
    for x, y, p in (('d8', 'd8b7', '26'), ('b7', 'efbdb7', '26'),
                    ('efbd', 'e9949d', '26'), ('b7', 'c2b7', '26'),
                    ('e9949d', 'efbd', '29'), ('c2b7', 'a1a4', '30')):
        assert (x, y, p) in moves
        if p == '29':
            assert q.hex() == 'e9949dc2b7'
        stream = q+bytes.fromhex(y)
        assert stream.startswith(bytes.fromhex(x))
        q = stream[len(x)//2:]
        assert q
    assert q.hex() == 'efbda1a4'
    print('Local U G S control reaches', q.hex(), flush=True)


def compile_ugsc(folder):
    compile_checker(folder)
    compile_any(folder)
    src = Path('forward_l_any.cpp').read_text()
    base = src[:src.index('void makeCaps(')]
    assert base.count('H=33') == 1
    (folder/'ugsc_base.inc').write_text(base.replace('H=33', 'H=35'))
    (folder/'ugsc_price.inc').write_text(src[src.index('bool possible('):src.index('void searchG(')])
    binary = folder/'ugsc'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, '-I', '.', 'forward_l_ugsc.cpp', '-o', binary], check=True)
    return binary


def check_caps(path):
    caps = list(map(int, path.read_text().split()))
    assert len(caps) == 2*45*36
    for all_high in (0, 1):
        top = []
        for m in range(45):
            offset = (45*all_high + m)*36
            row = caps[offset:offset+36]
            if m < 9:
                assert max(row) == -1
                continue
            top.append(max(row))
            loss = min(e-w for e, w in enumerate(row) if w >= 0)
            assert loss == (5 if m == 9 else 4 if m < (15 if all_high else 22) else 3)
        # Compare to the independent high-entry ceilings of NATIVE_ROOM.md.
        if all_high:
            assert top[:17] == [0,1,2,2,2,2,3,3,3,3,4,4,5,5,5,6,6]
            assert top[-1] == 14
        else:
            assert top[:17] == [0,1,1,1,2,2,2,2,3,3,4,4,4,4,5,5,6]
            assert top[-1] == 12
        print('C ceilings, leaves', '80-FF' if all_high else 'A1-FE', 'm=9..44', *top, flush=True)


def verify(folder):
    profiles()
    witness()
    table, pairs, prices, caps = (folder/name for name in ('catalogue', 'pairs', 'prices', 'caps'))
    tables(table)
    export(alphabet(table), pairs, prices)
    controls(table)
    binary = compile_ugsc(folder)
    start = perf_counter()
    with table.open() as source, caps.open('w') as out:
        run([binary], stdin=source, stdout=out, check=True)
    check_caps(caps)
    total = [0]*5
    print('U byte range, part, U states, before dot, after dot, C parses, accepted, seconds', flush=True)
    for lo, hi, parts in ((0, 14, 1), (15, 30, PARTS)):
        for part in range(parts):
            now = perf_counter()
            with table.open() as source:
                out = check_output([binary, pairs, caps, prices, *map(str, (lo, hi, part, parts))],
                                   stdin=source, text=True)
            row = list(map(int, out.split()))
            assert len(row) == 5 and row[-1] == 0
            print(lo, hi, f'{part+1}/{parts}', *row, round(perf_counter()-now, 2), flush=True)
            total = [x+y for x, y in zip(row, total)]
    print('Total', *total, 'seconds', round(perf_counter()-start, 2), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        verify(Path(directory))
