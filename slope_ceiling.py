"""An upper bound on the coefficient of the extra Byte count."""
from fractions import Fraction
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cuts import proofs
from excess_slope import lower
from implicit_global import NARROW, transitions
from implicit_prices import SCALE, check_split, prove
from larger import tables
from mappings import CODECS, alphabet, masks, units
from optimize import certify, offers, solve
from projection import floor

OUT = Path('out/slope-ceiling')


def meets(x,y,t):
    return x < 267 or 23*(y-2*((x+7)//8)-115) >= 85*(t-1)


def copyable():
    # X <= 8Y/5 and t <= 3Y/32 give an increasing lower bound.
    rate = 4-Fraction(8,5)-Fraction(340,23)*Fraction(3,32)
    assert rate>0 and 500*rate-7 >= 460-Fraction(340,23)
    tightened = []
    ties = []
    for y in range(1,500):
        for t in range(2,3*(y-12)//32+1):
            assert meets(y,y,t)
            if y>=267 and 23*(y-2*((y+7)//8)-115)==85*(t-1):
                ties.append((y,t))
            for n in range(1,y//20+1):
                for k in range(n-1,n+2):
                    spare = y-20*n-29*k-8*t-8*max(0,t-n)
                    if spare<0:
                        continue
                    x = y+12*n+11*k+min(k,spare//13)
                    if not meets(x,y,t):
                        # Fewer than eight spare bits rule out both a
                        # second pair and extra words in each paired group.
                        assert t<=n and spare<8
                        tightened.append((x,y,t,n,k,spare))
                        assert meets(x-3*t,y,t)
    assert ties == [(268,24)]
    assert tightened == [(267,186,2,4,3,3),(273,192,3,4,3,1)]
    # Verify the declared Kanji alternative used to save three bits.
    count = 0
    for c,_ in alphabet():
        pair = units(c).get(20)
        if pair and len(pair)==2:
            assert (20,8) in offers(c,False)[pair]
            count += 1
    assert count
    print('Copyable exceptions closed by Kanji',tightened,'pair count',count,flush=True)


def implicit(exe):
    check_split()
    old = dict(alphabet())
    records = transitions(old,masks(old),20,NARROW)
    assert NARROW.first==64 and NARROW.join==24
    run(['g++','-std=c++20','-O3','-DQR_IMPLICIT_SPLIT','-D_GLIBCXX_ASSERTIONS',
         'v10_lower.cpp','-o',exe],check=True)
    prove(exe,records,20,285*SCALE-1,23,floor=680,slope=16)
    print('Implicit Shift JIS with incompatible Hanzi requires 4Y-G >= 680+16t',flush=True)


def declared(folder):
    # Three retained openings and one native cell. Even if k>8,
    # this suffices for the proposed coefficient from t=15 onward.
    assert 23*(4*(24+28+24)+12+24*15-460) >= 340*(15-1)
    assert 23*24 > 340
    cap = max(4*((23*115+85*(t-1)-1)//23)-8*t for t in range(9))
    assert cap==496
    table, index, exe = (folder/n for n in ('rules','index','sweep'))
    tables(table)
    write_index(index)
    run(['g++','-std=c++20','-O3','-DQR_H7=8','-DQR_SLOPE=8','-D_GLIBCXX_ASSERTIONS',
         'sweep.cpp','-o',exe],check=True)
    with table.open() as source:
        result = check_output([exe,'fold',str(cap),index],text=True,stdin=source)
    check_declared(result)


def check_declared(result):
    rows = iter(result.splitlines())
    contacts = set()
    for d in (1,-1):
        tag,side,visits,n = next(rows).split()
        assert tag=='states' and int(side)==d and int(visits)>0
        for _ in range(int(n)):
            tag,side,price,f,a,b,left,right,k,flag = next(rows).split()
            assert tag=='end' and int(side)==d and int(price)==0
            k,f = int(k),int(f)
            assert 0<=k<=8 and 23*(f+8*k-460)>=340*(k-1)
            contacts.add((d,k,f))
        print('Direction',d,'visits',visits,'ends',n,flush=True)
    assert not list(rows)
    assert contacts == {(1,1,452),(1,1,464),(1,1,476),(1,1,488),
                        (1,2,468),(1,2,480),(1,2,492),(1,3,496),(1,5,492)}
    print('Retained (direction,extra,score)',sorted(contacts))


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    text = '😀'*8
    raw = text.encode()
    assert len(raw)==32
    for expanded,label in ((False,'strict'),(True,'expanded')):
        plan = solve(text,raw,0,expanded)
        assert plan.bits == next(proofs(text,raw,expanded))['bits'] == 268
        assert plan.segments == ((0,4,raw),)
        for level,version in zip('LMQH',(2,3,3,4),strict=True):
            v,p,png = certify(text,raw,level,expanded)
            assert v==version and p==plan
            (OUT/f'{level}-{label}.png').write_bytes(png)
            print(label,level,v,p.bits,'both readers',flush=True)
    assert floor(text,raw,0)==268
    t = len(raw)-len(raw.decode(CODECS[26]))
    assert t == 24
    base = 2*((268+7)//8)+115
    assert base == lower(268,1)
    assert lower(268,t)==252
    limit = Fraction(268-base,t-1)
    assert limit == Fraction(85,23) and 3 < limit < 4
    assert base+4*(t-1)==275
    print('X=Y=268, t=24. Coefficient at most',limit,'and 4 would require 275.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    copyable()
    with TemporaryDirectory() as tmp:
        implicit(Path(tmp)/'cut')
        declared(Path(tmp))
