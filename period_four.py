"""Sharp staircase when at least four extra Byte bytes are required."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cases import cycle
from cuts import proofs, words
from larger import TMP, tables
from optimize import capacity, certify, solve
from period_l import count, upper
from period_q import parse
from projection import floor
from staircase import induction

OUT = Path('out/period-four')
BUDGET = 552
PREFIX = '😀'


def check(rows):
    counts = Counter()
    assert len(rows) == 193
    maxima = {1:342,2:358,3:278,4:294}
    for side,p,g,first,last,end,start,k,_ in rows:
        assert side == start == end == 1 and last == 4
        ordinary = 3*p-g
        assert ordinary <= BUDGET
        if k == 0:
            assert first == 13 and ordinary >= 536
            assert ordinary+24*4 > BUDGET
            continue
        assert first == 4 and 1 <= k <= 5
        f = ordinary-24*k
        if f+24*max(k,4) > BUDGET:
            continue
        counts[k,f,p%8] += 1
        assert 532 <= f+24*max(k,4) <= BUDGET
        assert f+24*(max(k,4)+1) > BUDGET
        if p%8 == 1:
            assert f+24*max(k,4) == 532
        else:
            assert k <= 4 and p%8 == 6 and f == 448 and p <= maxima[k] < 369
    assert counts == {(1,436,1):2,(2,436,1):1,(4,436,1):2,(5,412,1):1,
                      (1,448,6):9,(2,448,6):10,(3,448,6):2,(4,448,6):1}
    print('Candidates by k, normalized score and price residue',sorted(counts.items()))
    n = 36
    cap = 8*n+120
    x,gain = upper(n,4)
    assert x*5 > 8*cap and gain*5 > 3*cap
    assert upper(n+1,4) == (x+32,gain+24)
    assert 4*cap-x-8 == 3*cap-gain-1 == BUDGET < 720
    assert BUDGET-532 < 24 < 48
    assert 4*(8*n+113)-532 == x and 3*(8*n+113)-532 == gain
    for k,p in maxima.items():
        y = p + 8*(2*(4-k)+1)
        assert y <= 398 and 4*y-544 <= x and 3*y-544 <= gain
    assert upper(41,4)[0] <= capacity(7,'L') < upper(42,4)[0] <= capacity(8,'L')
    assert capacity(3,'L') < 449 == 8*42+113 <= capacity(4,'L')
    print('All ceilings from 401. For strict 8-L and t at least four, Y >= 449',flush=True)


def cases():
    induction()
    for expanded in (False,True):
        assert dict(words(PREFIX,expanded,0)) == {PREFIX.encode():{(26,4)}}
    assert not words(PREFIX,False,3)
    assert dict(words('ط',False,26)) == {bytes.fromhex('d8b7'):{(0,4)}}
    assert not any(bytes.fromhex('a1a4').startswith(x) for x in words('·',False,0))
    for n in range(36,45):
        text,raw = cycle(n-4)
        text,raw = PREFIX+text,PREFIX.encode()+raw
        x,gain = upper(n,4)
        y = 8*n+113
        assert (gain,solve(text,raw,0,False).bits) == (x-y,x)
        new = solve(text,raw,0,True)
        assert new.bits == y and count(new) == 4
        if n not in (36,40,41,42):
            continue
        for expanded,version,bits in ((False,6 if n==36 else 7 if n<=41 else 8,x),(True,3 if n<=40 else 4,y)):
            v,plan,png = certify(text,raw,'L',expanded)
            assert (v,plan.bits) == (version,bits)
            assert next(proofs(text,raw,expanded))['bits'] == bits
            if expanded:
                assert count(plan) == 4 and floor(text,raw,0) == y
            tag = 'expanded' if expanded else 'strict'
            (OUT/f'{y}-{tag}.png').write_bytes(png)
        print('L, Y',y,'t 4 X',x,'both readers',raw.hex(),flush=True)


def verify(saved):
    OUT.mkdir(exist_ok=True,parents=True)
    path = OUT/'paths.txt'
    if saved:
        result = path.read_text()
        assert sha256(result.encode()).hexdigest() == '015210b994bb10aaef044426d25244d679ceb351fd9d933adbb2deb5c18f18c3'
    else:
        TMP.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=TMP,prefix='period_four_') as folder:
            root = Path(folder)
            tables(root/'table')
            write_index(root/'index')
            run(['g++','-std=c++20','-O3','-D_GLIBCXX_ASSERTIONS',f'-DQR_H7={BUDGET//24}',
                 'sweep.cpp','-o',root/'check'],check=True)
            with (root/'table').open() as source:
                result = check_output([root/'check','fold',str(BUDGET),root/'index'],
                                      stdin=source,text=True)
    check(parse(result))
    cases()
    if not saved:
        path.write_text(result)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli = ArgumentParser()
    cli.add_argument('--saved',action='store_true',help='inspect archived terminal summaries')
    verify(cli.parse_args().saved)
