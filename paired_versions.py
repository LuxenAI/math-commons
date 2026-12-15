"""Extend all 160 minimum destination versions to the paired grammar."""
from csv import writer
from itertools import product
from pathlib import Path

from area import records
from optimize import HEADER, band_of, capacity


def charges(i,j):
    """Bounds on sY-X with and without a Byte header."""
    s = 4 if i==0 else 5
    changes = s*12
    header = {m:s*h[j] for m,h in HEADER.items()}
    native = 13*s-(8*s+8)
    k = changes+header[8]+native
    h = changes+header[13]+native
    assert h>k
    # Pure packing on 25 must have even total length. Charge two
    # characters and one header, allowing mixed modes and extra splits.
    packed = changes+min(header[m]-HEADER[m][i]+payload*(s-1)
                         for m,payload in ((1,7),(2,11)))
    assert packed>=k
    terminal = changes+header[8]+header[13]+3*native
    # At least two nonterminal essential blocks contain Hanzi.
    cost = 2*h+2*k+terminal
    return s,cost,cost+header[4]


def verify():
    for i,j in product(range(3),repeat=2):
        print('Widths',i,j,'factor, no Byte, Byte',*charges(i,j))
    assert charges(0,0)==(4,660,708)
    assert charges(1,1)==(5,899,999)
    dest = Path('out/paired-versions.csv')
    dest.parent.mkdir(exist_ok=True)
    seen = set()
    tested = 0
    special = []
    gaps = {}
    with dest.open('w',newline='') as f:
        table = writer(f)
        table.writerow(['level','base','paired_floor','expanded_witness','expanded_bits'])
        for level,b,w,_,_,example,y,t,r in records():
            assert (level,b) not in seen and w==example
            assert '\ufeff' not in t and '\ufffd' not in t and r
            seen.add((level,b))
            table.writerow([level,b,w,example,y])
            for v in range(1,w):
                tested+=1
                i,j = band_of(b-1),band_of(v)
                s,nobyte,byte = charges(i,j)
                old = capacity(b-1,level)
                budget = capacity(v,level)
                delta = s*budget-old
                assert byte>=delta
                if nobyte<delta:
                    # All five declarations are additional to the body.
                    assert (8*s+8)*(budget-5*12)<=13*old
                    special.append((level,b,v))
                gap = byte-delta,level,b,v
                gaps[i,j] = min(gaps.get((i,j),gap),gap)
    assert seen==set(product('LMQH',range(1,41)))
    assert special==[('L',10,4)]
    print('Minimum Byte margins by band',sorted(gaps.items()))
    print('Additional no-Byte test',special)
    print('Rejected',tested,'lower versions, matched every one of',len(seen),'floors')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
