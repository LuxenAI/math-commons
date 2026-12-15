"""Shortest inputs at the minimum excess for dropping two versions."""
from pathlib import Path

from gap_frontier import near
from gap_savings import EXPECTED
from gap_two import LIMIT, START
from optimize import HEADER, band_of, capacity, certify
from paired import first
from emit import stream

OUT = Path('out/gap-lengths')
MINIMUM = {'L':58,'M':46,'Q':53}


def destinations():
    for level,n in MINIMUM.items():
        k = LIMIT[level]
        for v in range(START[level],39):
            j = band_of(v)
            if v==26:
                assert 40*(n-1)+8*k<=capacity(v+1,level)
            elif v!=(13 if level=='Q' else 9):
                assert j==band_of(v+1)
                assert capacity(v,level)+EXPECTED[j][k-30]+12<=capacity(v+1,level)
    for mode in (1,2,4,8,13):
        body = {1:4,2:6,4:8,8:13,13:13}[mode]
        assert 12+max(HEADER[mode])+body<=40+8*(mode in (8,13))


def enough(rows,level):
    k = LIMIT[level]
    v = 13 if level=='Q' else 9
    miss = capacity(v+1,level)+1
    smallest = 10**6
    for (h,x,y),(text,raw) in rows.items():
        if h>k or (level=='M' and h==39) or y>capacity(v,level):
            continue
        outside = max(k-h,(miss-x-8*(k-h)+39)//40)
        if outside and y+18+7*(k>h)>capacity(v,level):
            continue
        smallest = min(smallest,len(text)+outside)
    print(level,'minimum possible scalars',smallest,flush=True)
    assert smallest==MINIMUM[level]


def l_price(rows):
    # Test all cheaper possibilities through 59 scalars. As in GAP_LMQ.md,
    # the opening credit is necessary and the initial suffix Byte is excluded.
    assert -523+max(12,72-4*15)<4*2193-5*1855
    survivors = []
    for (h,x,y),(t,r) in rows.items():
        if h!=39 or y>1855:
            continue
        for n in range(1,60-len(t)):
            if x+40*n<2193:
                continue
            for b in range(1,n+1):
                for p in range(n-b+1):
                    if x+40*b+21*p+8*(n-b-p)<2193:
                        continue
                    low = max(32*b+16*p,2193-x-8*b-2*p)
                    high = 1855-y+12
                    if not p:
                        low = max(low,32*b+8*(n-b))
                        high = min(high,32*b+8*(n-b))
                    if low<=high:
                        survivors.append((x,y,len(t),n,b,p))
    print('L through 59 and below 1856',sorted(survivors),flush=True)
    assert sorted(survivors)==[(1573,1363,43,16,15,1),(1573,1366,43,16,15,1)]
    assert 1573+15*40+5+8<2193


def witness(level,text,raw,x,y):
    v = 13 if level=='Q' else 9
    assert len(text)==MINIMUM[level] and len(raw)-len(text)==LIMIT[level]
    print(level,len(text),'scalars',len(raw),'bytes',flush=True)
    for name,solver,target,price in (('previous',certify,v+2,x),('paired',first,v,y)):
        ver,p,image = solver(text,raw,level)
        assert (ver,p.bits)==(target,price)
        assert len(stream(ver,p.segments))==price
        dest = OUT/f'{level}-{name}'
        dest.with_suffix('.png').write_bytes(image)
        dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in p.segments))
        print(ver,p.bits,'both readers passed',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    destinations()
    assert -674+132<4*2193-5*1856
    assert -523+132<4*1729-5*1456
    low = {39:4*2193-5*1856-60,40:4*1729-5*1456-132,41:4*1729-5*1456-60}
    rows = near(0,4,5,low,ceiling=1856)
    enough(rows,'L')
    enough(rows,'M')
    l_price(rows)
    t,r = rows[39,1634,1420]
    witness('L','€Ą'*7+t,b'\x80\xc0'*7+r,2194,1856)
    t,r = rows[41,1696,1429]
    witness('M','Ą'+t,b'\xc0'+r,1736,1449)
    assert EXPECTED[1][10]+24<2089-1952
    rows = near(1,1,1,{41:113,42:125},ceiling=1952,other=1)
    enough(rows,'Q')
    t,r = rows[42,1849,1703]
    witness('Q','€Ą'*3+t,b'\x80\xc0'*3+r,2089,1931)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
