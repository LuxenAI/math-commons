"""Version 10-M verification. See FORWARD_M.md and FORWARD_SWAP.md."""
from collections import Counter
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import proofs
from forward_swap import MORE, UGSC, USGC, alignment, export
from larger import TMP, tables
from optimize import HEADER, capacity, certify, solve
from projection import floor
from v10_further import example

X, Z = capacity(9, 'M')+1, capacity(10, 'M')
CEILING = 553
NAMES = ('U S G C', 'extra Hanzi runs', 'U G S C')


def profiles(order):
    assert (X, Z) == (1457, 1728)
    headers = 4*12+2*(HEADER[4][0]+HEADER[13][0])
    assert headers == 104
    extra = order == MORE
    left = CEILING-headers-int(extra)*(12+HEADER[13][0])
    valid = []
    for n in range(2+int(extra), left//13+1):
        for m in range(1, (left-13*n)//8+1):
            for b in range(2 if order == USGC else 0, (left-13*n-8*m)//8+1):
                a = left-13*n-8*(b+m)
                if not b and a < 8:
                    continue
                size = m+2*n+b
                assert size+3*a//10 < 256
                for s in range((b+3)//4, b//2+1):
                    count = m+n+s
                    if 8*size+24*count+(a if a >= 8 else 0) < X:
                        continue
                    e = size-count
                    direct = 8*size+12*count+e+20*(3*a//10)
                    runs = 8*size+24*min(count, 2*e+1)+a
                    valid.append((b, min(direct, runs)))
    result = len(valid), max(b for b, _ in valid), max(k for _, k in valid)
    assert result == ((2224, 24, 1195), (384, 14, 1077), (2380, 24, 1224))[order]
    assert result[2] < X
    print(NAMES[order], 'profiles, U byte cap, implicit price cap', result, flush=True)
    return result[1]


def witness():
    text, raw = example('M')
    v, base, _ = certify(text, raw, 'M', False)
    w, expanded, _ = certify(text, raw, 'M', True)
    assert (v, w, base.bits, expanded.bits) == (10, 5, 1727, 554)
    assert solve(text, raw, 0, False).bits == 1459
    assert [row['bits'] for row in proofs(text, raw, False)][:2] == [1459, 1727]
    assert floor(text, raw, 0) == 554
    assert [(e, m, len(data)) for e, m, data in expanded.segments] == [
        (26, 4, 2), (30, 13, 2), (29, 13, 34), (22, 4, 25)]
    print('Control 1459 / 1727 / 554 bits, both readers', flush=True)


def compile_checker(folder):
    # Reuse the whole Q search before its driver. The sole changes
    # are the two capacity parameters and one array dimension.
    source, marker, _ = Path('forward_swap.cpp').read_text().partition('int main(')
    assert marker and source.count('X=1057,Z=1232') == source.count('H=30,R=48') == 1
    source = source.replace('X=1057,Z=1232', f'X={X},Z={Z}').replace('H=30,R=48', 'H=35,R=48')
    (folder/'forward_m.inc').write_text(source)
    binary = folder/'forward-m'
    run(['g++', '-std=c++20', '-O3', '-D_GLIBCXX_ASSERTIONS', '-Wall', '-Wextra',
         '-I', folder, 'forward_m.cpp', '-o', binary], check=True)
    return binary


def rounded_allowance():
    # Every isolated nonempty ASCII segment has its own header.
    # Three digits already cost 24 bits, as do three Byte characters.
    for k in range(1, 256):
        costs = (8*k, HEADER[1][0]+(10*k+2)//3, HEADER[2][0]+(11*k+1)//2)
        assert min(costs) >= 8*min(3, k)


def final_test(contacts):
    rows = Counter()
    for b, s, n, page, m, d, f in contacts:
        room = CEILING-104-8*(b+m)-13*n
        assert room >= 0
        for omitted in range(room//8+1):
            for ends in range(int(bool(omitted)), min(2, omitted)+1):
                # A high U identity has at least two bytes.
                if ends == 2 and omitted < 3:
                    continue
                a = room-8*omitted
                w = 8*(s+n+m+ends)+d-f
                core = 40*n+32*m+8*b+24*s-d+8*omitted+24*ends
                allowance = a+12*int(b > 2*s or b == 0) if a >= 8 else 0
                if w > Z-X or core+allowance < X:
                    continue
                # All surviving ends have an open Byte run at either
                # side and room for at most two ASCII scalars.
                assert 0 < 2*s == b and a < 24
                corrected = core+8*(a//8)
                assert corrected < X
                rows[a, core+allowance, corrected] += 1
    print('End allowance, initial and refined narrow limits, count', flush=True)
    for key, count in sorted(rows.items()):
        print(*key, count, flush=True)
    assert rows


def verify(folder):
    caps = [profiles(order) for order in (USGC, MORE, UGSC)]
    rounded_allowance()
    witness()
    binary = compile_checker(folder)
    table, prices, cert = (folder/name for name in ('catalogue', 'pairs', 'potentials'))
    tables(table)
    pages, native = alignment(table)
    export(pages, prices, cert)
    for cap, b, order in [(554, 2, USGC)]+[(CEILING, caps[o], o) for o in (MORE, USGC, UGSC)]:
        print('Ceiling', cap, NAMES[order], flush=True)
        with table.open() as data:
            raw = check_output([binary, str(cap), str(b), prices, cert, str(order), *native],
                               stdin=data, text=True)
        print(raw, end='', flush=True)
        lines = raw.splitlines()
        assert lines[0] == 'Reverse controls 613 witness loss 3'
        contacts = [tuple(map(int, row.split()[1:])) for row in lines if row.startswith('Contact ')]
        layers = [row for row in lines if row.startswith('UTF-8 ')]
        parts = 6 if order == UGSC else 1
        divisions = [row for row in lines if row.startswith('Partition ')]
        assert divisions == [f'Partition {k+1} of {parts}' for k in range(parts)]
        assert len(lines) == 1+parts+len(contacts)+len(layers)
        assert layers and int(layers[-1].split()[8]) == len(contacts)
        if cap == 554:
            assert (2, 1, 18, 22, 25, 101, 185) in contacts
            assert 8*(1+18+25)+101-185 == 1727-1459
        elif order == USGC:
            assert len(contacts) == 35 and all(row[3] == 22 for row in contacts)
            final_test(contacts)
        else:
            assert not contacts and int(layers[-1].split()[10]) == 0
    print('Verified forward Hanzi minimum', CEILING+1, 'bits at level M')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        verify(Path(folder))
