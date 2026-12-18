"""Price minima at the sharp two-version gaps at L, M and Q. See GAP_LMQ.md."""
from pathlib import Path

from emit import stream
from gap_frontier import near
from gap_savings import EXPECTED, intervals
from optimize import HEADER, band_of, capacity, certify
from paired import first

OUT = Path('out/gap-lmq')

def exclude_l(table):
    # The best interval needs a reused declaration. An unpaid Byte
    # immediately after the closing Hanzi is also impossible.
    threshold=4*2193-5*1851
    assert -523+12<threshold and -523+72-4*15<threshold
    assert -674+132<threshold
    labels=[]
    for h,x,y in table:
        if h!=39 or y>1851:
            continue
        limit=1851-y+12
        for b in range(1,limit//32+1):
            for p in range((limit-32*b)//16+1):
                lo=2193-x-8*b-2*p-32*b
                hi=limit-32*b
                if lo<=hi:
                    labels.append((x,y,b,p,lo,hi))
    assert sorted(labels)==[(1573,1363,15,0,20,20),(1573,1363,15,1,18,20),
                           (1581,1371,15,0,12,12),(1589,1379,15,0,4,4)]
    for x,y,b,p,lo,hi in sorted(labels):
        print('L interval',x,y,'Byte',b,'packed',p,'residual',lo,hi)
        if not p:
            assert not any(k%8==0 for k in range(lo,hi+1))
        else:
            # Isolated packed singleton, or the initial suffix gap before
            # the first Byte segment with five digits.
            assert (lo,hi)==(18,20)
            assert 5+8<lo+2
            assert 5+40<lo+2+12+20
    for m in (1,2):
        for n in range(1,12):
            bits=HEADER[m][0]+((10*n+2)//3 if m==1 else (11*n+1)//2)
            if 8*n>bits:
                assert bits>=28
                if 18<=bits-12<=20:
                    assert (m,n)==(1,5)
            if 8*n>bits+12:
                assert bits>=34
            if 18<=bits<=20:
                assert n==1


def exclude_m(table):
    threshold=4*1729-5*1448
    assert -523+132<threshold
    tests=0
    for h,x,y in table:
        if h<40 or y>1448:
            continue
        z=1448-y
        # Charge at least seven extra bits if a non-Byte segment
        # must be native, or eight if a Byte spelling is longer.
        for b in range(z//20+1):
            for p in range(z//18+1):
                if 20*b+18*p+7*(h==40)>z:
                    continue
                if not b+p:
                    if h==41:
                        assert x<1729
                    continue
                joins=min(b+p,2) if h==40 else int(b>0)
                # All-Byte exteriors pay 8 per byte and 12 per
                # opening or declaration, even after a join credit.
                budget=z if p else z-z%4
                assert x+budget+8*b+2*p+12*joins<1729,(x,y,b,p)
                tests+=1
    print('M nonempty exterior count tests',tests)


def lower():
    # Two-version destinations strictly after the earliest exceed
    # the proposed prices already at the preceding capacity.
    for level,v,limit in [('L',9,1851),('M',9,1448),('Q',13,1930)]:
        lowest={'L':8,'M':9,'Q':12}[level]
        k={'L':39,'M':41,'Q':42}[level]
        for a in range(lowest,v):
            j=band_of(a)
            assert j==band_of(a+1)
            assert capacity(a,level)+EXPECTED[j][k-30]+12<=capacity(a+1,level)
        assert capacity(v,level)>limit
    assert capacity(14,'Q')+1-EXPECTED[1][12]-12==1931
    limits={39:4*2193-5*1851-60,40:4*1729-5*1448-132,41:4*1729-5*1448-60}
    assert limits=={39:-543,40:-456,41:-384}
    table=near(0,4,5,limits,ceiling=1851)
    assert len(table)==522
    exclude_l(table)
    exclude_m(table)
    return table


def check(level,t,r,x,y):
    v,k={'L':(9,39),'M':(9,41),'Q':(13,42)}[level]
    assert len(r)-len(t)==k
    print(level,len(t),'scalars',len(r),'bytes',flush=True)
    for tag,f,ver,bits in (('previous',certify,v+2,x),('paired',first,v,y)):
        a,p,png=f(t,r,level)
        assert a==ver and len(stream(a,p.segments))==p.bits==bits
        dest=OUT/f'{level}-{tag}'
        dest.with_suffix('.png').write_bytes(png)
        dest.with_suffix('.txt').write_text(t+'\n'+r.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in p.segments))
        print(tag,a,bits,'spare',capacity(a,level)-bits,'both readers',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    table=lower()
    t,r=table[39,1573,1363]
    check('L','Ą€'*7+'Ą'+t+'00',b'\xc0\x80'*7+b'\xc0'+r+b'00',2194,1852)
    t,r=table[41,1696,1429]
    check('M','Ą'+t,b'\xc0'+r,1736,1449)
    _,t,r,_=intervals(1,42)[42]
    check('Q','Ąa'+t+'0'*79,b'\xc0a'+r+b'0'*79,2089,1931)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
