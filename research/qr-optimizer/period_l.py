"""Three sharp narrow staircases and the exact 8-L to 3-L prices. PERIOD_L.md."""
from collections import Counter
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cases import cycle
from cuts import proofs, words
from larger import TMP, tables
from mappings import CODECS
from optimize import capacity, certify, solve
from period_q import parse
from projection import floor
from staircase import induction

OUT = Path(__file__).resolve().parent/'out'/'period-l'
PREFIX = {1:'',2:'߿',3:'☃'}


def upper(n,q):
    return 32*n+16-24*q, 24*n-97-24*q


def example(n,q):
    assert n >= 35 and q in PREFIX
    a = PREFIX[q]
    text,raw = cycle(n-len(a.encode()))
    return a+text,a.encode()+raw


def alternate():
    return ('ط·‘ĪˇŪĻˇŽĶЗ®гЗЎгЧ°ЧАзАчАїАПАЯАпАяА’Р’ВВ\xa0',
            bytes.fromhex('d8b7a1a4a1aecfb7dea6b7aed3c7aee3c7a1e3d7b0d7c0e7'
                          'c0f7c0bfc0cfc0dfc0efc0ffc092d092c2c2a0'))


def count(plan):
    return sum(len(b)-len(b.decode(CODECS[e])) for e,m,b in plan.segments if m == 4)


def controls():
    induction()
    for prefix in ('߿','☃'):
        for expanded in (False,True):
            assert dict(words(prefix,expanded,0)) == {prefix.encode():{(26,4)}}
        assert not words(prefix,False,3)
    # A strict spelling must change declaration after the prefix.
    assert dict(words('ط',False,26)) == {bytes.fromhex('d8b7'):{(0,4)}}
    assert not any(bytes.fromhex('a1a4').startswith(x) for x in words('·',False,0))
    for n in range(35,39):
        for q in PREFIX:
            text,raw = example(n,q)
            base = solve(text,raw,0,False)
            new = solve(text,raw,0,True)
            assert count(new) == q and new.bits == 8*n+113
            assert (base.bits,base.bits-new.bits) == upper(n,q)
    print('Three starts and four cycle residues verified',flush=True)


def physical(rows):
    assert [capacity(v,'L') for v in (2,3,7,8)] == [272,440,1248,1552]
    assert [upper(40,q)[0] for q in PREFIX] == [1272,1248,1224]
    assert upper(39,1)[0] == 1240
    # A counterexample to the version-7 ceiling costs at most 504 score.
    assert 4*440-1256 == 504 and 504-460 < 48
    possible = set()
    for _,p,g,_,_,_,_,k,_ in rows:
        f = 3*p-g
        if k != 1 or f > 504:
            continue
        assert f >= 460 and p%8 in (1,6)
        for y in range(433,441):
            if (y-p)%8 or 4*y-f < 1256:
                continue
            if y == 438 and f < 496:
                assert f == 472 and p <= 342
                omitted = (438-p)//8
                high = omitted - (496-f)//24
                assert high >= 11
                assert 4*y-f-24*(high-1) < 1256
                continue
            possible.add((y,4*y-f))
    assert possible == {(433,1272),(438,1256)}
    print('8-L to 3-L requires t=1. Expanded price and strict maximum',sorted(possible),flush=True)


def check(rows):
    counts = Counter()
    for direction,p,g,first,last,end,start,k,_ in rows:
        assert direction == start == end == 1 and first == last == 4
        assert 1 <= k <= 3
        f = 3*p-g-24*k
        counts[k,f,p%8] += 1
        assert f >= 436
        if f > 456:
            continue
        if p%8 == 1:
            assert f == 436
        else:
            assert f == 448 and p%8 == 6
            assert p <= {1:342,2:358,3:278}[k] < 369
    assert len(rows) == 94
    print('Terminal counts by retained k, normalized score, residue',sorted(counts.items()),flush=True)
    # Check the constants at the first step. Each subsequent step
    # adds 32 or 24 to the two targets and eight to the ceiling.
    n = 35
    cap = 8*n+120
    for q in PREFIX:
        x,gain = upper(n,q)
        assert x*5 > 8*cap and gain*5 > 3*cap
        assert upper(n+1,q) == (x+32,gain+24)
        score = 456+24*q
        assert 4*cap-x-8 == 3*cap-gain-1 == score <= 528
        assert 4*(8*n+113)-436-24*q == x
        assert 3*(8*n+113)-436-24*q == gain
        for k in range(1,q+1):
            limit = {1:342,2:358,3:278}[k]+8*(2*(q-k)+1)
            assert limit <= 350+16*(q-1)
            assert 4*limit-448-24*q <= x
            assert 3*limit-448-24*q <= gain
    print('Simultaneous absolute and saving bounds for every ceiling from 393',flush=True)
    physical(rows)


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    cases = [(q,433,upper(40,q)[0],example(40,q)) for q in PREFIX]
    cases.append((1,438,1256,alternate()))
    cases.extend((q,441,upper(41,q)[0],example(41,q)) for q in (2,3))
    for t,y,x,(text,raw) in cases:
        for expanded,version,bits in ((False,8 if x > 1248 else 7,x),(True,3 if y <= 440 else 4,y)):
            v,plan,png = certify(text,raw,'L',expanded)
            assert (v,plan.bits) == (version,bits)
            assert next(proofs(text,raw,expanded))['bits'] == bits
            if expanded:
                assert count(plan) == t and floor(text,raw,0) == y
            tag = 'expanded' if expanded else 'strict'
            (OUT/f'{y}-{t}-{tag}.png').write_bytes(png)
        print('L, Y',y,'t',t,'X',x,'both readers',raw.hex(),flush=True)


def verify():
    controls()
    budget = 528
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP,prefix='period_l_') as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index')
        run(['g++','-std=c++20','-O3',f'-DQR_H7={budget//24}',
             'sweep.cpp','-o',root/'check'],check=True)
        with (root/'table').open() as source:
            result = check_output([root/'check','fold',str(budget),root/'index'],
                                  stdin=source,text=True)
        check(parse(result))
    witnesses()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
