"""Strict price comparison at M for the order C G S U. See SWAP_M.md."""
from subprocess import run

import dot_reach
import swap_price
from larger import TMP
from optimize import capacity


# Ceiling, ASCII present, nonempty UTF-8 count layers, visits to C states.
CHECKS = ((554, False, 53, 7542144), (546, False, 47, 1121122),
          (554, True, 47, 3828532))


def arithmetic():
    x, z = capacity(9, 'M')+1, capacity(10, 'M')
    assert (x, z) == (1457, 1728)
    dot_reach.verify()
    latin = list(dot_reach.profiles(x-20, z-28, 546))
    assert len(latin) == 574 and max(b for m, n, b, s in latin) == 24
    counts = []
    for n in range(2, (554-104)//13+1):
        for m in range(1, (554-104-13*n)//8+1):
            for b in range(2, (554-104-13*n-8*m)//8+1):
                q = 554-104-13*n-8*(m+b)
                for s in range((b+3)//4, b//2+1):
                    N, T = m+2*n+b, m+n+s
                    g = 8*N+24*T
                    assert n < 36 and b-s+n < 60 and g-x+q+12 < 400
                    assert N+3*q//10 < 256
                    if q < 8 or g+q < x:
                        continue
                    direct = 8*N+12*T+N-T+20*(3*q//10)
                    runs = 8*N+24*min(T, 2*(N-T)+1)+q
                    counts.append((m, b, min(direct, runs)))
    assert len(counts) == 1782
    assert min(m for m, b, limit in counts) == 14
    assert max(b for m, b, limit in counts) == 24
    assert max(limit for m, b, limit in counts) == 1215 < x
    print('ASCII profiles 1782, minimum C count 14, UTF-8 cap 24, implicit cap 1215')


def check(log, expected):
    ceiling, ascii_ends, layers, visits = expected
    seen = set()
    total = 0
    for line in log.splitlines():
        label, b, s, p, peak, v, count, t, contacts = line.split()
        assert (label, p, v, t) == ('UTF-8', 'peak', 'visited', 'terminals')
        b, s = int(b), int(s)
        assert 2 <= b <= 24 and 2*s <= b <= 4*s
        assert (b, s) not in seen and int(contacts) == 0
        assert int(peak) >= 0 and int(count) >= total
        seen.add((b, s))
        total = int(count)
    assert len(seen) == layers and total == visits and (24, 12) in seen
    print(ceiling, 'ASCII' if ascii_ends else 'no ASCII', layers, 'layers,',
          total, 'C visits, zero contacts', flush=True)


def verify():
    arithmetic()
    table, prices = swap_price.inputs()
    program = TMP/'swap-price-m'
    run(['g++', '-O3', '-Wall', '-Wextra', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
         'swap_price.cpp', '-o', program], check=True)
    for test in CHECKS:
        ceiling, ascii_ends = test[:2]
        args = [program, str(ceiling), '24', '3', '24', prices]
        if ascii_ends:
            args.append('ascii')
        with table.open() as data:
            result = run(args, stdin=data, check=True, text=True, capture_output=True)
        print(result.stdout, end='', flush=True)
        check(result.stdout, test)
    print('C G S U at 10-M needs at least 555 bits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
