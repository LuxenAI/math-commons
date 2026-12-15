"""The sharp 539-point lower bound at t=0, all ties and the 8-L cutoff."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cuts import proofs, words
from larger import TMP, tables
from mappings import CODECS
from optimize import capacity, certify, solve
from period_l import count
from period_q import parse
from projection import floor

OUT = Path('out/period-zero')
PRICES = tuple(range(608,681,8))
H = 'a1b1b1b1a1c0a1c0a1b1cce7a1c0'
B = ['ccbab7c0abf7b7a1acfdb7b7aea7','ccbaa1a1ccf7a1b7abfda1b7acfdb7b7aea7']
C = 'c7aec088d7aed088e7aea3f7ae81f7a1b6a1c6a1d6a1e6a1f6a1b3a1c3a1d3'
TAIL = ('b1c1c1d19f','b1c1c1d1d19f','a1e3b0c0c0d08f','a1e3b0b0c0c0d08f',
        'a1e3b0b0c0c0d0d08f','a1e3b0b0c0c0d0d08fdf')


def example(y):
    if y == 456:
        groups = ((29,'a1b1b1b1a1c0a1c0a1aec0a1'),(4,'bca1a1a5a1b7a5'),
                  (30,'a1b1a1a4'),(22,'a5a7a188a5c088a5d088bda3cda3dda3eda3fda3a7a3c2a0'))
    else:
        i = PRICES.index(y)
        groups = ((29,H),(6,B[int(i>=4)]),(30,'a1a4'),(22,C+TAIL[i if i<4 else i-4]))
    text = ''.join(bytes.fromhex(h).decode('euc_kr' if e==30 else CODECS[e]) for e,h in groups)
    return text,bytes.fromhex(''.join(h for e,h in groups))


def physical(rows):
    assert [capacity(v,'L') for v in (7,8)] == [1248,1552]
    assert 4*456-1256 == 568
    assert len(rows) == 16
    allowed = set()
    for d,p,g,a,b,end,start,k,_ in rows:
        assert d == start == end == 1 and (a,b,k) == (13,4,0)
        assert 3*p-g == 560 and 568-560 < 12
        for y in range(p,457,8):
            # Only the final Byte group may have uncharged words.
            # Copy the omitted words as one strict run at alignment.
            saved = 24*max(0,(y-p)//8-1)
            if 4*y-560-saved >= 1256:
                assert saved == 0
                allowed.add((y,4*y-560))
    assert allowed == {(456,1264)}
    print('Strict 8-L, minimum expanded price and maximum strict price at that point',allowed)


def equality(rows):
    assert sorted(rows) == [(1,p,3*p-536,13,4,1,1,0,0) for p in PRICES[:-1]]
    assert max(PRICES) < 741 and 3*360 > 2*539
    assert (20,8) in words('¶',False,0)[bytes.fromhex('81f7')]
    assert 8*2-13 == 3
    assert sorted({p+d for p in PRICES[:-1] for d in (0,8)}) == list(PRICES)
    print('Retained prices at score 536',*PRICES[:-1],flush=True)


def search():
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP,prefix='period_zero_') as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index')
        for flag,price,budget,test in [('','456',568,physical),('QR_ZERO_EXACT','fold',536,equality),
                                       ('QR_ZERO_PILCROW','fold',536,None)]:
            args = ['-D'+flag] if flag else []
            run(['g++','-std=c++20','-O3','-D_GLIBCXX_ASSERTIONS','-DQR_H7=0',*args,
                 'sweep.cpp','-o',root/'check'],check=True)
            with (root/'table').open() as source:
                result = check_output([root/'check',price,str(budget),root/'index'],
                                      stdin=source,text=True)
            rows = parse(result)
            if test:
                test(rows)
            else:
                assert not rows
                print('No terminal avoiding a separate strict 81 F7 run',flush=True)


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    for y in (456,)+PRICES:
        text,raw = example(y)
        x = 1264 if y==456 else 4*y-539
        assert solve(text,raw,0,False).bits == x
        z = solve(text,raw,1,False).bits
        chain = proofs(text,raw,False)
        assert (next(chain)['bits'],next(chain)['bits']) == (x,z)
        assert next(proofs(text,raw,True))['bits'] == floor(text,raw,0) == y
        versions = []
        for level in 'LMQH':
            pair = []
            for expanded in (False,True):
                v,plan,png = certify(text,raw,level,expanded)
                assert v <= 26
                if expanded:
                    assert v<=9 and plan.bits == y and count(plan)==0
                else:
                    assert plan.bits == (x if v<=9 else z)
                    if y!=456:
                        assert (20,8,bytes.fromhex('81f7')) in plan.segments
                tag = 'expanded' if expanded else 'strict'
                (OUT/f'{y}-{level}-{tag}.png').write_bytes(png)
                pair.append(v)
            if y==456 and level=='L':
                assert pair==[8,4]
            versions.append(f'{level} {pair[0]}->{pair[1]}')
        print('Y',y,'X',x,'middle',z,'both readers',*versions,flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
    witnesses()
