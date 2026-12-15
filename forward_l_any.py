"""All UTF-8 endings before a single shared dot at 10-L. See FORWARD_L_ANY.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from cuts import factors, proofs
from forward_l import SEARCH, X, Z, compile_checker, witness
from forward_l_repeat import inventory_repeat
from forward_swap import export
from larger import TMP, tables
from mappings import CODECS, HANZI, SHARED
from optimize import certify, solve
from projection import floor
from v10_681 import example


def compile_any(folder):
    source = Path('forward_l.cpp').read_text()

    def fragment(start, end):
        assert source.count(start) == source.count(end) == 1
        return source[source.index(start):source.index(end)]

    tools = fragment('bool high(Byte', '// Tests on the number')
    tools += fragment('struct Schedule{', 'void controlsL()')
    for original, updated in (
        ('return c>=161 && c<=254;', 'return unrestricted || (c>=161 && c<=254);'),
        ('for(int c=161;c<=254;c++)if(lang.ok[c])',
         'for(int c=128;c<=255;c++)if(high(c) && lang.ok[c])'),
    ):
        assert tools.count(original) == 1
        tools = tools.replace(original, updated)
    (folder/'forward_l_tools.inc').write_text(tools)
    binary = folder/'all'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, '-I', '.', 'forward_l_any.cpp', '-o', binary], check=True)
    return binary


def controls(path):
    text, raw = example('L')
    ((_, base),) = factors(text, raw, False)
    with path.open('w') as out:
        print('d8 d8b7\nb7 c2b7\nc2 d0a2\nb7 a1a4', file=out)
        for i, (x, _) in enumerate(base[:30]):
            print(x.hex(), raw[2*i:2*i+2].hex(), file=out)


def large(folder):
    table, pairs, weights, caps, paths = (folder/name for name in
        ('catalogue', 'pairs', 'potentials', 'caps', 'paths'))
    binary = compile_any(folder)
    controls(paths)
    start = perf_counter()
    with table.open() as data:
        run([binary, pairs, caps], stdin=data, check=True)
    print('Two leaf alphabets, 44 steps, seconds', round(perf_counter()-start, 2), flush=True)
    print('U range part parts U-states dot-arrivals retained G-states C-parses accepted seconds', flush=True)
    total = [0]*6
    for lo, hi, parts in ((6, 14, 1), (15, 16, 1), (17, 20, 1), (21, 32, 16)):
        for part in range(parts):
            start = perf_counter()
            args = [binary, pairs, caps, weights, paths, *map(str, (lo, hi, part, parts))]
            with table.open() as data:
                row = list(map(int, check_output(args, stdin=data, text=True).split()))
            assert len(row) == 6 and row[-1] == 0
            total = [a+b for a, b in zip(total, row)]
            print(lo, hi, part, parts, *row, round(perf_counter()-start, 2), flush=True)
    assert total == [40968984, 16649711, 6858881, 53500704, 74264, 0]
    print('Totals', *total, flush=True)


def profiles():
    # All high words, before removing identities or assuming a declaration.
    implicit = 0
    for b in range(2, 576//8+1):
        for s in range((b+3)//4, b//2+1):
            for g in range(1, (576-8*b)//13):
                for m in range(1, (576-8*b-13*(g+1))//8+1):
                    a = 576-8*(b+m)-13*(g+1)
                    n, t = b+2+2*g+m, s+1+g+m
                    assert a >= 0 and n+3*a//10 < 256
                    if 8*n+24*t+(a if a >= 8 else 0) < X:
                        continue
                    excess = n-t
                    direct = 8*n+12*t+excess+20*(3*a//10)
                    runs = 8*n+24*min(t, 2*excess+1)+a
                    implicit = max(implicit, min(direct, runs))
    assert implicit == 1580 < X
    # Active U. Aligned bytes at both ends enter m as virtual words.
    rows = []
    for b in range(4, 576//8+1):
        for s in range((b+2)//3, b//2+1):
            for g in range(1, (576-8*b)//13):
                for m in range(1, (576-8*b-13*(g+1))//8+1):
                    a = 576-8*(b+m)-13*(g+1)
                    n, t = b+2+2*g+m, s+1+g+m
                    w = (a+12*(b > 2*s)) if a >= 8 else 0
                    budget = 8*n+24*t+w-X
                    if budget >= 0 and 8*n+15*(n-t-1)+w >= 4*X-3*Z:
                        rows.append((b, s, g, m, budget, b-s+1+g))
    assert len(rows) == 2173 and min(r[2] for r in rows) == 2
    assert tuple(map(max, zip(*rows))) == (32, 16, 31, 44, 207, 34)
    print('Implicit ceiling', implicit, 'active profiles', len(rows), flush=True)


def two_bytes(table):
    from collections import defaultdict
    trailing = {c: data for c, data in SHARED.items() if c != '·'}
    assert len(trailing) == 113 and all(HANZI[c] == data for c, data in trailing.items())
    edges = defaultdict(list)
    first = set()
    fixed = bytes.fromhex('a1a4')
    with table.open() as rows:
        for line in rows:
            a, b, p, mode, mask, hit = line.split()
            x, y = bytes.fromhex(a), bytes.fromhex(b)
            if min(x) < 128:
                continue
            if p == '26':
                edges[x[0]].append((x, y))
            if p == '29' and mode == '13' and (x.startswith(fixed) or fixed.startswith(x)):
                first.add((a, b, int(mask)))
    assert first == {('a1', 'a1a6', 1 << 21), ('a1', 'a1ae', 1 << 9), ('a1', 'a1b1', 1 << 15)}
    short = [set() for _ in range(6)]
    short[0].add(b'')
    starts = [(x, y) for row in edges.values() for x, y in row if x != y and y.startswith(x)]
    for b, layer in enumerate(short):
        for q in layer:
            if q.startswith((b'\xb7', b'\xc2\xb7')):
                assert q in (b'\xb7', b'\xc2\xb7')
            for x, y in edges[q[0]] if q else starts:
                if b+len(y) < len(short) and (q+y).startswith(x):
                    short[b+len(y)].add((q+y)[len(x):])
    assert [len(layer) for layer in short] == [1, 0, 6, 3, 17, 30]
    incoming = defaultdict(set)
    active = [b'']
    seen = {b''}
    while active:
        q = active.pop()
        for x, y in edges[q[0]] if q else starts:
            if (q+y).startswith(x):
                r = (q+y)[len(x):]
                if len(r) <= 2:
                    incoming[r.hex()].add((q.hex(), x.hex(), y.hex()))
                    if r not in seen:
                        seen.add(r)
                        active.append(r)
    assert len(seen) == 44
    assert incoming['b7'] == {('', 'd8', 'd8b7')}
    assert incoming['c2b7'] == {('b7', 'b7', 'c2b7'), ('c2b7', 'c2b7', 'c2b7')}
    print('Short U counts', list(map(len, short)), 'two-byte graph', len(seen)-1,
          'positive states, three incoming edges', flush=True)


def boundary():
    g = bytes.fromhex(
        'a1aea4a1cba1a1cba1a6a1cba1afa1cba3aaa1b1cba3a1c1a1b1dcb9'
        'a1a6c1a1ecbaa1eda1a6b1a1ecbaa1d3a1a6a1c0a1eca1c2')
    c = bytes.fromhex('b1a1b2a1c0a7a1b1a1c2b1a7a7a1b1a8a7a3c2c2a090')
    u, dot = 'éط·'.encode(), bytes.fromhex('a1a4')
    text, raw = 'éط··'+g.decode(CODECS[29])+c.decode(CODECS[22]), u+dot+g+c
    v, base, _ = certify(text, raw, 'L', False)
    w, expanded, _ = certify(text, raw, 'L', True)
    assert (v, w, base.bits, expanded.bits) == (9, 5, 1856, 679)
    assert solve(text, raw, 1, False).bits == 2191
    assert [row['bits'] for row in proofs(text, raw, False)][:2] == [1856, 2191]
    assert floor(text, raw, 0) == 679
    assert expanded.segments == ((26, 4, u), (30, 13, dot), (29, 13, g), (22, 4, c))
    ((_, path),) = factors(text, raw, False)
    assert [x.hex() for x, _ in path[:4]] == ['c3a9', 'd8', 'b7', 'c2b7']
    lead = 60-sum(len(x) for x, _ in path[:30])
    for i, (x, _) in enumerate(path[30:], 1):
        lead += 1-len(x)
        assert (lead > 0) if i < 21 else (lead == 0)
    print('Extra contact', base.bits, 2191, expanded.bits, '9-L to 5-L, both readers', flush=True)


def small(folder):
    # Two high prefix runs and at least one later identity. Each of
    # the three consumes one place in m outside the actual C traversal.
    rows = []
    for g in range(1, (680-133)//13+1):
        for m in range(4, (680-133-13*g-16)//8+1):
            a, n = 680-133-13*g-8*m, 4+2*g+m
            total = 80+40*g+32*m+a
            if total-24 >= X and 8*n+15*(g+1)+a >= 4*X-3*Z:
                assert total-24*(1+m-7) <= 1500 < X
                rows.append((g, m))
    assert len(rows) == 49
    assert tuple(map(min, zip(*rows))) == (15, 22) and tuple(map(max, zip(*rows))) == (27, 42)
    print('Two prefix runs with later high C identities', len(rows), 'profiles', flush=True)
    src = Path('forward_l.cpp').read_text()
    for a, b, count in (
        ('max({8,24-maxD', 'max({16,24-maxD', 1),
        ('int w=cap[m][e]', 'int w=cap[m-3][e]', 1),
        ('last[g]-done', 'last[g]-3-done', 2),
        ('schedule.maximum(k.q,last[g],', 'schedule.maximum(k.q,last[g]-3,', 1),
        ('m<=last[g];m++)', 'm<=last[g]-3;m++)', 1),
        ('int t=m;t<=last[g]', 'int t=m+3;t<=last[g]', 1),
        ('int prefixRun=0;prefixRun<=int(asciiPrice && t>m);', 'int prefixRun=2;prefixRun<=2;', 1),
        ('wordLimit=(Y-133-13*lo-8*int(asciiPrice))/8;', 'wordLimit=(Y-133-13*lo-16)/8-3;', 1),
    ):
        assert src.count(a) == count
        src = src.replace(a, b)
    source, binary = folder/'two.cpp', folder/'two'
    source.write_text(src)
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', '.', source, '-o', binary], check=True)
    stats = [0]*5
    start = perf_counter()
    for p in SEARCH:
        args = [binary, '680', str(p), '15', '27', '0', '1', folder/'pairs', folder/'potentials', 'ascii']
        with (folder/'catalogue').open() as table:
            lines = check_output(args, stdin=table, text=True).splitlines()
        assert lines[:-1] == (['Contact 26 21 24 48 129'] if p == 22 else [])
        assert lines[-1].startswith('Counts ')
        stats = [a+int(b) for a, b in zip(stats, lines[-1].split()[1:], strict=True)]
    assert stats == [17756046, 357335, 5, 76, 1]
    assert 680-133-13*26-8*24 == 17
    assert 80+40*26+32*24-48+8*(17//8) == 1856 < X
    print('Two-byte counts', *stats, 'seconds', round(perf_counter()-start, 2), flush=True)


if __name__ == '__main__':
    from argparse import ArgumentParser
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser()
    parser.add_argument('--only', choices=('two', 'long', 'controls'))
    args = parser.parse_args()
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        folder = Path(directory)
        profiles()
        witness()
        boundary()
        table = folder/'catalogue'
        tables(table)
        pages = inventory_repeat(table)
        two_bytes(table)
        if args.only != 'controls':
            export(pages, folder/'pairs', folder/'potentials')
            compile_checker(folder)
            if args.only != 'long':
                small(folder)
            if args.only != 'two':
                large(folder)
