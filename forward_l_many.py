"""More dots in S after arbitrary UTF-8. See FORWARD_L_MANY.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from forward_l import X, Z, compile_checker, witness
from forward_l_any import two_bytes
from forward_l_repeat import inventory_repeat
from forward_swap import export
from larger import TMP, tables
from mappings import HANZI, SHARED, units
from pair_l import DOT, catalogue, predecessors

Y = 683


def profiles():
    implicit, rows = 0, []
    for b in range(17, (Y-104)//8+1):
        for s in range((b+3)//4, b//2+1):
            for g in range(2, (Y-104-8*b)//13):
                for m in range(1, (Y-104-8*b-13*(g+1))//8+1):
                    a = Y-104-8*(b+m)-13*(g+1)
                    n, t = b+2+2*g+m, s+1+g+m
                    assert a >= 0 and n+3*a//10 < 256
                    # All high bytes, including aligned identities.
                    if 8*n+24*t+(a if a >= 8 else 0) >= X:
                        excess = n-t
                        direct = 8*n+12*t+excess+20*(3*a//10)
                        runs = 8*n+24*min(t, 2*excess+1)+a
                        implicit = max(implicit, min(direct, runs))
                    # Active U. Omitted high bytes enter m.
                    if b > 3*s:
                        continue
                    w = (a+12*(b > 2*s)) if a >= 8 else 0
                    budget = 8*n+24*t+w-X
                    if budget >= 0 and 8*n+15*(n-t-1)+w >= 4*X-3*Z:
                        rows.append((b, s, g, m, b-s+1+g, budget))
    assert implicit == 1451 < X
    assert len(rows) == 876
    assert tuple(map(max, zip(*rows))) == (32, 16, 17, 44, 27, 126)
    print('Through', Y, 'implicit ceiling', implicit, 'active profiles', len(rows), flush=True)


def compile_many(folder):
    # Use the original U and G credit arithmetic and B7 offset recurrence.
    src = Path('forward_l_any.cpp').read_text()

    def section(begin, end):
        assert src.count(begin) == src.count(end) == 1
        return src[src.index(begin):src.index(end)]

    def change(text, before, after):
        assert text.count(before) == 1, before
        return text.replace(before, after)

    base = src[:src.index('int page,wordLimit')]
    base += section('using Table=', '#include "forward_l_tools.inc"')
    base += section('void profiles(){', '// Only a prefix')
    for before, after in (
        ('b=4;b<=V', 'b=17;b<=V'), ('g=1;g<=31', 'g=2;g<=31'),
        ('<=680;m++', '<=Y;m++'), ('int a=680-104', 'int a=Y-104'),
        ('total==2173', 'total==876'), ('front=3;front<=', 'front=9;front<='),
        ('int w=min(upper[e>2*g+2][m][e],e-(e>=2*g+2?3:1));',
         'int w=e-(e>=2*g?3:1); if(!i)u=min(u,r-1);'),
    ):
        base = change(base, before, after)
    (folder/'many_base.inc').write_text(base)
    tests = section('struct Emit{', '    if(p==22 && all_of')
    tests = change(tests, 'firstG.can(q,p+1,2)', 'sharedWords.reaches(q,p+1,true)')
    (folder/'many_tests.inc').write_text(tests+'    return true;\n}\n')
    walk = section('Layer work[', 'void controls(')
    walk = change(walk, 'return k.q.size()<3 || k.dx>=D',
                  'return k.q.size()<9 || !additional(k.q) || k.dx>=D')
    walk = change(walk, '<<states<<" "<<parses<<" "<<accepted', '<<states<<" "<<accepted')
    (folder/'many_walk.inc').write_text(walk)
    binary = folder/'many'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, 'forward_l_many.cpp', '-o', binary], check=True)
    return binary


def fixtures(path):
    rows = (
        ('d8b7 c2b7 d8a2 c2b7 d8b7 e28099 c2b7 cea8',
         'd8 b7 c2 b7 d8 a2 c2b7 d8', '·’·', 'b7 e28099 c2b7', 17),
        ('e9acaf c5b8 e9a1ab d189 c2a1 e5b7b7 e58faf e288aa',
         'e9ac af c5b8 e9 a1 abd1 89c2 a1e5', '··', 'b7 b7', 21),
    )
    with path.open('w') as out:
        for raw, ux, text, sx, b in rows:
            assert len(bytes.fromhex(raw)) == b
            q = b''
            for i, (a, y) in enumerate(zip((ux+' '+sx).split(),
                    [bytes.fromhex(w) for w in raw.split()]+[SHARED[c] for c in text], strict=True)):
                c = y.decode() if i < 8 else text[i-8]
                x = bytes.fromhex(a)
                assert x in units(c).values() and (q+y).startswith(x)
                q = (q+y)[len(x):]
                assert q and (i != 8 or len(q) == 9)
                print(a, y.hex(), file=out)
            print('Local', b, text, 'final queue', q.hex(), flush=True)


def verify(folder):
    witness()
    profiles()
    table, pairs, prices, paths = (folder/name for name in ('catalogue', 'pairs', 'prices', 'paths'))
    tables(table)
    pages = inventory_repeat(table)
    two_bytes(table)
    shared, _ = catalogue(table)
    predecessors(shared)
    assert {x.hex() for x, y, _ in shared if y == DOT and min(x) >= 128} == {'b7', 'c2b7'}
    assert all(HANZI[c] == y for c, y in SHARED.items() if c != '·')
    export(pages, pairs, prices)
    fixtures(paths)
    compile_checker(folder)
    binary = compile_many(folder)
    start = perf_counter()
    with table.open() as data:
        log = check_output([binary, pairs, prices, paths, str(Y)], stdin=data, text=True)
    assert log.splitlines() == [
        'Positive U closure 9 34 262 2004 17259 189795 1859691 157811',
        'U bytes 17 second 10 adjacent 0',
        'U bytes 18 second 2 adjacent 0',
        'U bytes 19 second 10 adjacent 0',
        'U bytes 20 second 2 adjacent 0',
        'U bytes 21 second 16 adjacent 6',
        '2911427 580877 93853 8250 0',
        'Further S steps 22421 marks 22304',
    ]
    print('Traversal columns U-states dot-arrivals retained G-states accepted-C')
    print(log, end='')
    print('Traversal seconds', round(perf_counter()-start, 2), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        verify(Path(directory))
