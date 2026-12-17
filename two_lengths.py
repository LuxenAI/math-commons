"""Independent scalar and byte minima at every correction level. See TWO_LENGTHS.md."""
from pathlib import Path
from subprocess import check_output, run

import earliest
from first_two import CASE
from one_area import normalized
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'two-lengths'
PROGRAM = ROOT/'.tmp'/'two-lengths'
WITNESSES = (
    ('”±±÷≤●●♂♂｡癸癸聖聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝嘶嘶驼邯邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dce2978fa1f1e29982a1e1a1e799b8e1a1e8819690b9d7de979ce99e9ce8'
     'dfcddee59da4c0a4c0a4dbd6e999aac5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e7'
     'be9de3b6e598b69a7ccdd5cdd5baaabaaae4f0d1c2e6af94e4baa5',
     (1870,2090,2142),(1730,1934,1986), (('Q',15,13),)),
    ('”±±÷≤●●♂♂｡癸癸聖聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯邯漯漯蓿崖豈姣姣比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1e799b8e1a1e8819690b9d7de979ce99e9ce8dfcd'
     'dea95bc0a4c0a4dbd69486c5e3c5bb42f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6f4c6e3'
     'b6e3b69a7ccdd5cdd5baaabaaae4f0e4f0d1c2e6afe5a7a3e6af94e4baa5',
     (2034,2265,2331),(1790,2001,2067), (('H',18,16),)),
    ('”±±÷÷≤●●♂♂｡癸癸帷聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶嘶驼邯邯漯漯崖崖豈比亥',
     'a1b1b1a1c0f7a1c2a1dca1b4a1f1a1f1a1e1a1acd1e1a1e1a190b9d7de979ceefee8dfcddea9'
     '5bc0a4c0a4dbd6b3adc5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e3b6bc529a7ccd'
     'd5cdd5baaabaaae4f0b156d1c2e6af94e4baa5',
     (1862,2090,2146),(1711,1921,1979), (('Q',15,13),)),
    ('”±±÷÷÷÷≤●●♂♂｡癸癸帷聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯邯漯漯蓿崖豈姣比亥',
     'a1b1b1a1c0f7baf7a1c2a1dca1b4a1f18189a1e1a1b9efe1a1e1a190b9d7de979ceefee8dfcd'
     'dea95bc0a4c0a4dbd69486c5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6f4c6e3b6e3'
     'b69a7ccdd5cdd5baaabaaae4f0e4f0d1c2e6afe6af94e4baa5',
     (2042,2268,2342),(1812,2016,2090), (('H',18,16),)),
    ('”±±÷÷≤●●♂♂｡癸癸聖聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝嘶嘶驼邯邯漯漯蓿崖豈比亥',
     'a1b1b1a1c0c3b7a1c2a1dca1b4a1f1a1f1a1e1a1e799b8e1a1e8819690b9d7de979ce99e9ce8'
     'dfcddea95bc0a4c0a4dbd69486c5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e7be9d'
     'e3b6e598b69a7ccdd5cdd5baaabaaae4f0e4f0d1c2e6af94e4baa5',
     (1965,2196,2256),(1768,1980,2040), (('L',11,9),)),
    ('”±±÷÷÷÷÷÷÷÷÷÷≤●●♂♂｡癸聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶嘶驼邯邯漯漯崖豈比亥',
     'a1b1b1a1c0f7baf7baf7baf7baf7a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ceefee8'
     'dfcddea95bc0a4c0a4dbd6b3adc5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e3b6bc'
     '529a7ccdd5cdd5baaabaaae4f0d1c2e6af94e4baa5',
     (1930,2195,2243),(1818,2072,2126), (('L',11,9),)),
    CASE,
)


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    previous = earliest.OUT
    try:
        earliest.OUT = OUT
        for case in WITNESSES:
            earliest.check(*case)
    finally:
        earliest.OUT = previous


def frontiers(i,j,length,cap,limit):
    x,y,graph = normalized(i,j,float('inf'),lengths=True)
    for m,charge in enumerate((length,cap),1):
        lines = [f'{len(graph)} {m} {x} {y} {charge} {limit}']
        for terminal,edges in graph:
            lines.append(f'{int(terminal)} {len(edges)}')
            lines.extend(f'{v} {dx} {dy} {1 if m==1 else l}' for v,dx,dy,l in edges)
        result = check_output([PROGRAM],input=('\n'.join(lines)+'\n').encode())
        rows = [tuple(map(int,line.split())) for line in result.splitlines()]
        assert set(n for n,_,_ in rows)==set(range(33 if m==1 else 63,charge+1))
        assert all(a<c or (a==c and b<d and u<v)
                   for (a,b,u),(c,d,v) in zip(rows,rows[1:]))
        print('Widths',i,j,'charge',charge,'records',len(rows),flush=True)
        yield m,rows


def equal(rows,price,opening):
    # Each join costing twelve bits needs a dependent word on the same side.
    return tuple(max(x-y for _,y,x in rows if y<=price-opening*k) for k in range(3))


def bound(rows,limit,price,unit,change):
    # r is an upper bound on exterior length, permitting padding in the bound.
    best = 0
    for n,y,x in rows:
        r = limit-n
        if r<0 or y>price:
            continue
        headroom = price-y+min(2,r)*12+change*r
        best = max(best,x+min(unit*r,headroom))
    return best


def verify():
    PROGRAM.parent.mkdir(exist_ok=True,parents=True)
    run(['g++','-Wall','-Wextra','-O3','-std=c++17',
         ROOT/'two_lengths.cpp','-o',PROGRAM],check=True)
    for m,rows in frontiers(0,0,50,96,1552):
        gap = equal(rows,capacity(8,'L'),20)
        print('8-L gaps',gap)
        assert max(v+12*k for k,v in enumerate(gap))<=capacity(9,'L')-capacity(8,'L')
    for m,rows in frontiers(1,0,50,96,1856):
        unit = 64 if m==1 else 40
        upper = bound(rows,50 if m==1 else 96,capacity(9,'L'),unit,8)
        print('9-L upper',upper)
        assert upper==(2192 if m==1 else 2174)
        assert upper<=capacity(10,'L')
    for m,rows in frontiers(1,1,52,100,2024):
        unit = 64 if m==1 else 40
        for e,v in [('Q',12),('H',14),('H',15)]:
            gap = equal(rows,capacity(v,e),28)
            print(e,v,'gaps',gap)
            assert max(z+12*k for k,z in enumerate(gap))<=capacity(v+1,e)-capacity(v,e)
        for e,v,a,b,c,d in [('L',9,50,96,2192,2174),('Q',13,48,94,2036,2076),
                            ('H',16,52,100,2252,2264)]:
            length = a if m==1 else b
            if e!='L':
                upper = bound(rows,length,capacity(v,e),unit,0)
                print(e,v,'upper',upper)
                assert upper==(c if m==1 else d)
                assert upper<=capacity(v+1,e)
            ceiling = max(x+unit*(length-n) for n,_,x in rows if n<=length)
            print(e,'later middle ceiling',ceiling,'wide',unit*length)
            for w in range(v+1,39):
                assert (ceiling if band_of(w+1)==1 else unit*length)<=capacity(w+1,e)
    witnesses()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
