"""Audit the shortcut in paired.first against an ungated search."""
from collections import Counter
from random import Random

from block_floor import catalogue
from cases import cycle, hotel, section
from earliest import CASES
from joint_floor import whole
from joint_lengths import build
from length_bound import BASE, floor_bits, recipe
from mappings import units
from optimize import HEADER, capacity, offers, solve
from orbit import example
from paired import can_improve, declared, divergent_possible, first
from projection import SET
from pulse_reach import cases as pulse_cases, sample


def copies():
    seen = Counter()
    for c,m,x in catalogue():
        for e in SET:
            if whole(e,x)==c:
                assert (e,m) in offers(c,True)[x]
                seen[e,m]+=1
    assert seen=={(20,8):6872,(29,13):7104,(30,13):114}
    print('Aligned native labels',seen,flush=True)


def direct(t,d,j):
    # Enumerate the three lengths of the recipe without endpoint reductions.
    h,b,l = (HEADER[i][j] for i in (1,4,8))
    best = float('inf')
    for x in range(min(t,d)+1):
        for y in range((d-x+2)//3,t-x+1):
            z = t-x-y
            price = min(16*x,l+13*x)
            price+=b+8*(y+d-x) if y else 0
            price+=h+(10*z+2)//3 if z else 0
            best = min(best,price)
    return BASE[j]+best


def formulas():
    count = 0
    for j in range(3):
        for t in range(61):
            for d in range(3*t+1):
                price = direct(t,d,j)
                r = recipe(33+t,63+t+d,j)
                if r.special:
                    assert j==1 and price-r.bits=={(6,8):5,(7,9):2}[t,d]
                else:
                    assert price==r.bits,(j,t,d,price,r)
                count+=1
        for m,n in ((32,62),(33,64),(100,129),(107,360)):
            assert floor_bits(m,n,j)==float('inf')
    print('Formula checks against every recipe split',count,flush=True)


def inputs():
    for n in range(32,49):
        yield cycle(n)
    for n in range(7):
        yield section(n)
    yield hotel()
    for n in (0,1,2,4,6,8,12,17):
        yield example(n)
    for text,data,*_ in CASES:
        yield text,bytes.fromhex(data)
    for t,d in ((0,0),(1,1),(6,8),(7,9),(9,9),(31,56),(33,8),(33,99)):
        for j in (0,1):
            yield build(33+t,63+t+d,j)[:2]
    # Mix ASCII, implicit-only Hanzi, Latin-1, Shift JIS, UTF-8 and invalid pairs.
    rng = Random(17391)
    for i in range(72):
        text = ''.join(rng.choices(' ”±·京葉駅7:C亥π∧Ж✓⓪𠀀¥ﾎ',k=rng.randrange(4,57)))
        raw = b''.join(rng.choice(sorted(set(units(c).values()))) for c in text)
        if i%5==0:
            raw = raw[:-1]+b'?'
        yield text,raw
    for pieces,*_ in pulse_cases()[:4]:
        yield sample(pieces,1)
    yield 'A\ufeff','A\ufeff'.encode()


def compare():
    stats = Counter()
    for text,raw in inputs():
        for j,hi in enumerate((9,26,40)):
            aligned = solve(text,raw,j)
            paired = declared(text,raw,j)
            a = aligned.bits if aligned else float('inf')
            p = paired.bits if paired else float('inf')
            for level in 'LMQH':
                cap = capacity(hi,level)
                limit = min(a-1,cap)
                keep = divergent_possible(text,raw,j,limit)
                if not keep:
                    assert p>limit,(j,level,text,raw.hex(),a,p)
                    if floor_bits(len(text),len(raw),j)==float('inf'):
                        stats['length impossible']+=1
                    elif floor_bits(len(text),len(raw),j)>limit:
                        stats['price']+=1
                    else:
                        stats['endpoints']+=1
                else:
                    stats['kept']+=1
                if can_improve(text,raw,j,aligned,limit):
                    stats['after saving bound']+=1
                else:
                    assert p>limit,(j,level,text,raw.hex(),a,p)
                if p<=limit:
                    stats['improved']+=1
            stats['band checks']+=1
    assert stats=={'band checks':390,'length impossible':720,'price':423,
                   'endpoints':287,'kept':130,'after saving bound':130,'improved':91}
    print('Search comparisons',stats,flush=True)
    for level,n,want in (('L',17,16),('M',34,25)):
        v,p,_ = first(*example(n),level)
        assert v==want
        print('Orbit',level,n,v,p.bits,'both readers')
    for level,want in zip('LMQH',(12,14,17,19)):
        pieces = pulse_cases()[2 if level=='H' else 1][0]
        v,p,_ = first(*sample(pieces,1),level)
        assert v==want
        print('Pulse',level,v,p.bits,'both readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    formulas()
    copies()
    compare()
