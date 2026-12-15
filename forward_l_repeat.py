"""The UTF-8 prefix can depart before the last ط. See FORWARD_L_REPEAT.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from cuts import factors
from forward_l import X, Z, compile_checker, inventory, witness
from forward_l_ends import counts_ext
from forward_swap import export
from hanzi_exit import check_exit
from larger import TMP, tables
from mappings import CODECS, HANZI, units
from optimize import HEADER
from pair_l import PAGES
from v10_681 import G, example


def counts():
    assert (X, Z) == (1857, 2192)
    header = 4*12+2*(HEADER[4][0]+HEADER[13][0])
    assert header == 104
    rows = []
    for b in range(16, (680-header)//8+1):
        for s in range((b+3)//3, b//2+1):
            for g in range(1, (680-header-8*b)//13):
                for m in range(1, (680-header-8*b-13*(g+1))//8+1):
                    a = 680-header-8*(b+m)-13*(g+1)
                    assert a >= 0
                    w = (a+12*(b > 2*s)) if a >= 8 else 0
                    n, t = b+2+2*g+m, s+1+g+m
                    assert n+3*a//10 < 256
                    budget = 8*n+24*t+w-X
                    if budget >= 24 and 8*n+15*(n-t-1)+w >= 4*X-3*Z:
                        rows.append((b, s, g, m, b-s+1+g, budget))
    assert len(rows) == 390
    assert tuple(map(max, zip(*rows))) == (29, 14, 16, 43, 25, 123)
    assert max(d for b, s, g, m, e, d in rows if b == 16 and s == 8) == 119
    print('Earlier departure', len(rows), 'profiles, max U 29 bytes, max G 16, max C 43', flush=True)


def inventory_repeat(table):
    check_exit()
    pages = inventory(table)
    counts_ext(table)
    assert units('ط') == {8: b'\xd7', 24: b'\xd8', 26: b'\xd8\xb7'}
    assert units('·')[24] == b'\xb7' and units('·')[26] == b'\xc2\xb7'
    assert 'ط' not in HANZI and '·' not in HANZI
    terms = 0
    for p, rules in pages.items():
        for x, y, d in rules:
            if len(x) > 1 and min(x) >= 128 and x.endswith(y):
                c = y.decode(CODECS[p])
                assert len(x) == 2 and d == 1
                assert {e for e, data in units(c).items() if x == data} == {26}
                terms += 1
    assert terms == 313
    with table.open() as rows:
        for line in rows:
            a, b, p, mode, mask, _ = line.split()
            x, y = bytes.fromhex(a), bytes.fromhex(b)
            if p == '26':
                assert 2 <= len(y) <= 3
                c = y.decode()
                assert int(mask) == sum(1 << e for e, v in units(c).items() if v == x)
                if int(mask) == 1 << 29:
                    assert (HANZI.get(c) == x) == (161 <= x[0] <= 164 or 176 <= x[0] <= 250)
            if min(x) >= 128 and (int(p) in PAGES or mode == '13'):
                assert not (int(mask) & (1 << 20)) or len(x) == 2
    print('Declared first whole ط, exclusive UTF-8 C terminals', terms, flush=True)
    return pages


def controls(path):
    with path.open('w') as out:
        for raw, words in (
            ('d0a0 c2a0 d8a2 c2a0 d8b7 c2a2 c2a0 d8b7', 'd0 a0 c2 a0 d8 a2 c2a0 d8'),
            ('d8b8 c5be d8a5 d195 d8b7 c48b d195 d8b7', 'd8 b8 c5 be d8 a5 d195 d8'),
        ):
            for a, b in zip(words.split(), raw.split(), strict=True):
                assert bytes.fromhex(a) in units(bytes.fromhex(b).decode()).values()
                print(a, b, file=out)
            print('b7 a1a4', file=out)
        text, raw = example('L')
        ((_, base),) = factors(text, raw, False)
        assert raw[:60] == bytes.fromhex('d8b7a1a4')+G
        for i, (x, _) in enumerate(base[:30]):
            print(x.hex(), raw[2*i:2*i+2].hex(), file=out)


def verify(folder):
    counts()
    witness()
    table, pairs, costs, paths = (folder/name for name in ('catalogue', 'pairs', 'prices', 'paths'))
    tables(table)
    export(inventory_repeat(table), pairs, costs)
    controls(paths)
    # This produces forward_l_base.inc in the temporary directory.
    compile_checker(folder)
    binary = folder/'forward-l-repeat'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, 'forward_l_repeat.cpp', '-o', binary], check=True)
    start = perf_counter()
    with table.open() as data:
        result = check_output([binary, pairs, costs, paths], stdin=data, text=True)
    print(result, end='')
    print('Traversal seconds', round(perf_counter()-start, 2), flush=True)
    assert result.splitlines() == [
        'Controls U 120 rejected, 24 retained, 681 witness passes G and C',
        'U states 1630982 dot arrivals 488022 retained 441570',
        'G states 1315000 C parses 131908 accepted 0',
    ]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        verify(Path(directory))
