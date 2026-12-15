"""Bound the reverse four-segment shape with a version 10-L base. See SWAP_L.md."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import dot_reach
from larger import TMP
from optimize import capacity
import swap_price

CEILING = 674
# Count the nonempty suffix layers and all final-page visits.
CHECKS = (('regular', 28, 62, 930189),
          ('latin', 24, 47, 342392),
          ('ascii', 30, 61, 288916))


def arithmetic():
    x, z = capacity(9, 'L')+1, capacity(10, 'L')
    assert (x, z) == (1857, 2192)
    for name, bmax, _, _ in CHECKS[:2]:
        implicit = int(name == 'latin')
        rows = list(dot_reach.profiles(x-20*implicit, z-28*implicit, CEILING-8*implicit))
        assert len(rows) == (788 if implicit else 1061)
        assert max(r[2] for r in rows) == bmax
        print(name, 'profiles', len(rows), 'UTF-8 bytes through', bmax)
    counts = []
    for n in range(2, (CEILING-104)//13+1):
        for m in range(1, (CEILING-104-13*n)//8+1):
            for b in range(2, (CEILING-104-13*n-8*m)//8+1):
                q = CEILING-104-13*n-8*(m+b)
                for s in range((b+3)//4, b//2+1):
                    N, T = m+2*n+b, m+n+s
                    g = 8*N+24*T
                    assert n < 45 and b-s+n < 60 and g-x+q+12 < 400
                    assert N+3*q//10 < 256
                    if q < 8 or g+q < x:
                        continue
                    direct = 8*N+12*T+N-T+20*(3*q//10)
                    runs = 8*N+24*min(T, 2*(N-T)+1)+q
                    counts.append((m, b, min(direct, runs)))
    summary = len(counts), min(t[0] for t in counts), max(t[1] for t in counts), max(t[2] for t in counts)
    assert summary == (4400, 19, CHECKS[2][1], 1531) and summary[-1] < x
    print('ASCII profiles, minimum C words, maximum U bytes, implicit cap', *summary, flush=True)


def byte_edge(table):
    # Reverse scan starts inside U. All two-byte base choices must
    # be proper suffixes of the first active expanded UTF-8 scalar.
    first = set()
    adjacent = set()
    for line in table.read_text().splitlines():
        old, new, page, mode, mask, _ = line.split()
        if (page, mode) not in (('26', '4'), ('30', '13')):
            continue
        x, y = bytes.fromhex(old), bytes.fromhex(new)
        if page == '26' and len(x) < len(y) and y.endswith(x) and len(x) > 1:
            first.add((old, new, int(mask)))
        if int(mask) & (1 << 29) and (y+b'\xe4').endswith(x):
            adjacent.add((page, old, new))
    assert first == {('baa5', 'e4baa5', 1 << 29)}
    assert not adjacent
    print('U edge BAA5 is forced on 29 and cannot extend on that page', flush=True)


def compile_checker(folder):
    # Share the synchronized parser with the forward calculation. Here
    # every word is reversed by the input routine in swap_price.cpp.
    src = Path('forward_swap.cpp').read_text()
    start, end = '// For one subinterval:', '// Validate contractions'
    assert src.count(start) == src.count(end) == 1
    (folder/'swap_l.inc').write_text(src[src.index(start):src.index(end)])
    exe = folder/'swap-l'
    run(['g++', '-iquote', folder, '-O3', '-Wall', '-Wextra', '-std=c++20',
         '-D_GLIBCXX_ASSERTIONS', '-DQR_SWAP_L', 'swap_price.cpp', '-o', exe], check=True)
    return exe


def check(exe, table, prices, ceiling, name, bmax):
    args = [exe, str(ceiling-8*(name == 'latin')), str(bmax), '3', '24', prices]
    if name != 'regular':
        args.append(name)
    with table.open() as inp:
        result = run(args, stdin=inp, capture_output=True, text=True, check=True)
    return validate(result.stderr, result.stdout, ceiling, name, bmax)


def validate(history, output, ceiling, name, bmax):
    layers = history.splitlines()
    assert layers.pop(0) == 'Control histories 71'
    rows = output.splitlines()
    if ceiling == 460:
        assert 'Survivor 5 12 15 15 98 186' in rows
        print('Positive Q control and 71 inverse histories passed', flush=True)
        return
    print(name, 'ceiling', ceiling, 'U cap', bmax, flush=True)
    seen = set()
    total = 0
    for line, summary in zip(layers, rows, strict=True):
        tag, b, s, number = line.split()
        assert tag == 'Layer' and int(number) > 0 and (b, s) not in seen
        seen.add((b, s))
        assert 2 <= int(b) <= bmax and 2*int(s) <= int(b) <= 4*int(s)
        label, i, j, p, peak, v, visits, t, contacts = summary.split()
        assert (label, i, j, p, v, t) == ('UTF-8', b, s, 'peak', 'visited', 'terminals')
        assert int(contacts) == 0 and int(peak) >= 0 and int(visits) >= total
        print(summary)
        total = int(visits)
    assert seen
    print('Nonempty layers', len(seen), 'C visits', total, flush=True)
    return len(seen), total


def verify():
    arithmetic()
    table, prices = swap_price.inputs()
    byte_edge(table)
    with TemporaryDirectory(dir=TMP) as tmp:
        exe = compile_checker(Path(tmp))
        check(exe, table, prices, 460, 'regular', 10)
        for name, bmax, layers, visits in CHECKS:
            assert check(exe, table, prices, CEILING, name, bmax) == (layers, visits)
    print('C G S U at 10-L needs at least', CEILING+1, 'bits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
