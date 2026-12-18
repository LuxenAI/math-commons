"""Verify the direct version 10-L family. See FORWARD_L.md."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from cuts import factors, proofs
from forward_swap import export
from larger import TMP, tables
from mappings import CODECS, HANZI, SHARED, units
from optimize import HEADER, capacity, certify, solve
from pair_l import PAGES, catalogue
from projection import floor
from v10_681 import C, G, QUEUE, example

X, Z = capacity(9, 'L')+1, capacity(10, 'L')
SEARCH = (4, 7, 9, 15, 21, 22, 23, 24)
THROUGH = 680
# Split the largest price slices by their queue at the fifteenth G word.
PARTS = {
    (669, 24): 2, (672, 23): 3, (674, 25): 4,
    (675, 22): 3,
    (676, 27): 3,
    (677, 24): 8,
    (678, 21): 4,
    (678, 29): 8,
    (679, 26): 8,
    (680, 23): 8,
    (680, 31): 2,
}


def counts():
    assert (X, Z) == (1857, 2192)
    assert 4*12+2*(HEADER[4][0]+HEADER[13][0])+16+13 == 133
    profiles = []
    for g in range(1, 43):
        for m in range(1, (680-133-13*g)//8+1):
            n = 4+2*g+m
            assert n < 256
            if 8*n+15*(g+1) < 4*X-3*Z or 80+40*g+32*m-24 < X:
                continue
            assert 15 <= g <= 31 and 18 <= m <= 44
            # A C13 exit would force at least m-5 joins on C.
            assert 80+40*g+32*m-24*(1+m-5) < X
            profiles.append((g, m))
    assert {g for g, m in profiles} == set(range(15, 32))
    assert len(profiles) == 52
    print('Affordable count outer cover', len(profiles), 'profiles', flush=True)
    return sorted((133+13*g+8*m, g, m) for g, m in profiles)


def productive(rules):
    rules = [(x, y[0]) for x, y, _ in rules if min(x) >= 128]
    seen = set(range(161, 255))
    while True:
        new = {y for x, y in rules if set(x) <= seen}
        if new <= seen:
            break
        seen |= new
    roots = {x[0] for x, y in rules if len(x) == 2 and x[1] == y} & seen
    used = roots.copy()
    while True:
        new = {c for x, y in rules if y in used and set(x) <= seen for c in x}
        if new <= used:
            break
        used |= new
    return roots, {(x, y) for x, y in rules if y in used and set(x) <= seen}


def inventory(table):
    shared, pages = catalogue(table)
    assert SHARED['·'] == bytes.fromhex('a1a4')
    first = bytes.fromhex('d8b7a1a4')
    paths = {(e, x, y) for e, x in units('ط').items() for y in units('·').values()
             if first.startswith(x+y)}
    assert paths == {(24, b'\xd8', b'\xb7')} and units('·')[24] == b'\xb7'
    assert all(not y.startswith(x) for x, y, _ in shared if y == first[2:])
    ordinary = set()
    with table.open() as rows:
        for row in rows:
            a, b, page, mode, mask, hit = row.split()
            if int(page) in PAGES and int(mask) == 1 << 29:
                word = bytes.fromhex(a)
                c = bytes.fromhex(b).decode(CODECS[int(page)])
                assert (HANZI.get(c) == word) == (161 <= word[0] <= 164 or 176 <= word[0] <= 250)
            if (page, mode) != ('29', '13'):
                continue
            x, y = bytes.fromhex(a), bytes.fromhex(b)
            c = y.decode('gb2312')
            assert not int(hit) and int(mask) == sum(1<<e for e, z in units(c).items() if z == x)
            assert len(x) <= 3
            ordinary.add((x, y))
    assert ordinary == {(x, y) for c, y in HANZI.items() for x in units(c).values()}
    high = {(x, y) for x, y in ordinary if min(x) >= 161 and max(x) <= 254}
    # First arrival at length one, then all transitions preserving one.
    one = {y[1] for x, y in high if len(x) == 3 and x[-1] == y[0]}
    while True:
        extra = {y[1] for x, y in high if len(x) == 2 and x[0] in one and x[1] == y[0]}
        if extra <= one:
            break
        one |= extra
    assert bytes(sorted(one)).hex() == 'a5abc3d7d8d9dadbdddfe1e5eaeef2f9fcfe'
    assert all(not (len(x) == 3 and x[0] in one and x[1:] == y) for x, y in high)
    for p, rules in pages.items():
        assert all(len(x) == 2 and d == 1 for x, y, d in rules
                   if min(x) >= 128 and len(x) > 1 and x.endswith(y))
        if p in SEARCH:
            continue
        roots, moves = productive(rules)
        assert not one & roots
        changed = {(x.hex(), y) for x, y in moves if x != bytes([y])}
        if p == 8:
            assert roots == {0xc2}
            assert changed == {('d8a2', 0xc2), ('d8b8', 0xd8), ('d8b9', 0xd9),
                               ('d8ba', 0xda), ('d9', 0xd8), ('da', 0xd9), ('db', 0xda)}
            assert all(not ({0xa2, 0xb8, 0xb9, 0xba} & {x[0]}) for x, _ in moves)
            assert {x for x, y in high if y.hex() == 'd8a2'} == {bytes.fromhex('d8a2')}
        elif p == 13:
            assert changed == {('e0b8a2', 0xc2)}
        else:
            assert not changed
    assert set(pages) == set(PAGES) and len(set(PAGES)-set(SEARCH)) == 11
    print('One-byte leads', len(one), 'direct page exclusions', len(PAGES)-len(SEARCH), flush=True)
    return pages


def witness():
    text, raw = example('L')
    v, base, _ = certify(text, raw, 'L', False)
    w, expanded, _ = certify(text, raw, 'L', True)
    assert (v, w, base.bits, expanded.bits) == (10, 5, 2188, 681)
    assert solve(text, raw, 0, False).bits == 1860
    assert [row['bits'] for row in proofs(text, raw, False)][:2] == [1860, 2188]
    assert floor(text, raw, 0) == 681
    assert expanded.segments == ((26, 4, raw[:2]), (30, 13, raw[2:4]), (29, 13, G), (22, 4, C))
    ((_, words),) = factors(text, raw, False)
    end = sum(len(x) for x, labels in words[:-len(C)])
    assert raw[end:-len(C)] == QUEUE and len(QUEUE) == 10
    assert QUEUE.hex() == 'a1d3a1aea1c0a1eca1c2'
    print('Control 1860 / 2188 / 681 bits, both readers', flush=True)


def compile_checker(folder):
    source = Path('forward_swap.cpp').read_text()

    def section(begin, end):
        assert source.count(begin) == source.count(end) == 1
        return source[source.index(begin):source.index(end)]

    head = source[:source.index('// Base words')]
    assert head.count('X=1057,Z=1232') == 1
    head = head.replace('X=1057,Z=1232', f'X={X},Z={Z}')
    header = head + section('struct State{', '// The future includes') + 'constexpr int R=48;\n'
    header += section('struct PairPrices{', '// Validate contractions')
    (folder/'forward_l_base.inc').write_text(header)
    binary = folder/'forward-l'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, 'forward_l.cpp', '-o', binary], check=True)
    return binary


def verify(folder, extension, slices):
    profiles = counts()
    witness()
    table, pairs, potentials = (folder/name for name in ('catalogue', 'pairs', 'potentials'))
    tables(table)
    export(inventory(table), pairs, potentials)
    binary = compile_checker(folder)

    def check(page, ceiling, lo, hi, parts, exact=False):
        start = perf_counter()
        stats = [0]*5
        for part in range(parts):
            args = [binary, *map(str, (ceiling, page, lo, hi, part, parts)), pairs, potentials]
            if exact:
                args.append('exact')
            with table.open() as data:
                lines = check_output(args, stdin=data, text=True).splitlines()
            assert lines and lines[-1].startswith('Counts ') and len(lines[-1].split()) == 6
            if ceiling == 681:
                assert lines[:-1] == ['Controls 67121', 'Contact 28 23 23 76 172']
                print('ECI 22 reverse controls 67121', flush=True)
            else:
                assert len(lines) == 1
            for i, u in enumerate(lines[-1].split()[1:]):
                stats[i] += int(u)
        assert stats[-1] == int(ceiling == 681)
        print(page, ceiling, lo, hi, parts, *stats, round(perf_counter()-start, 2), flush=True)

    print('Page cap g-min g-max parts states candidates relaxed C-states contacts seconds', flush=True)
    if extension:
        ceiling, lo, hi, parts = extension
        assert 669 <= ceiling <= 680 and 15 <= lo <= hi <= 31 and parts >= 1
        check(22, ceiling, lo, hi, parts)
        return
    check(22, 681, 28, 28, 1, exact=True)
    if not slices:
        for page in SEARCH:
            if page == 22:
                continue
            for lo, hi in ((15, 22), (23, 27), (28, 31)):
                check(page, 680, lo, hi, 4 if (page, lo) == (7, 23) else 1)
        for lo, hi in ((15, 22), (23, 27), (28, 31)):
            check(22, 668, lo, hi, 1)
        print('Through 668 excluded and through 680 only ECI 22 survives.', flush=True)
    first, last = slices or (669, THROUGH)
    assert 669 <= first <= last <= 680
    print('Additional exact prices on ECI 22', first, last, flush=True)
    for price, g, m in profiles:
        if first <= price <= last:
            check(22, price, g, g, PARTS.get((price, g), 1), exact=True)
    if not slices:
        print('The direct order has exact minimum', last+1, 'bits.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--slices', nargs=2, type=int, metavar=('FIRST_PRICE', 'LAST_PRICE'))
    mode.add_argument('--extend', nargs=4, type=int, metavar=('CEILING', 'FIRST_G', 'LAST_G', 'PARTS'))
    args = parser.parse_args()
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as temp:
        verify(Path(temp), args.extend, args.slices)
