"""Least byte-count gap needed to save two versions. See GAP_TWO.md."""
from pathlib import Path

from cuts import proofs
from earliest import lead
from emit import render, stream
from gap_savings import EXPECTED, intervals
from mappings import units
from optimize import HEADER, band_of, capacity, offers, solve
from paired import declared
from projection import units as cpp_units
from transfer_floor import window

OUT = Path('out/gap-two')
LIMIT = {'L':39,'M':41,'Q':42,'H':39}
START = {'L':8,'M':9,'Q':12,'H':14}
CROSS = {9:(4,5),26:(20,21)}


def charges():
    # Every valid Byte assignment can absorb any clean ASCII character.
    for c in map(chr,range(32,127)):
        assert set(units(c))==set(units('0'))
        assert all(x==c.encode() for x in units(c).values())
    assert (29,13) not in offers('比',True)[b'\x94\xe4']
    assert (29,4) in offers('亥',True)[b'\xba\xa5']
    for m,body in ((1,4),(2,6),(4,8),(8,13),(13,13)):
        h,i,j=HEADER[m]
        assert 4*(i+body)-5*(h+body)<=(12 if m==4 else -10)
        if m in (1,2):
            assert 4*(i+body+3)-5*(h+body+3)<=-12
        assert 20*(j+body)-21*(i+body)<={1:20,2:19,4:-28,8:13,13:9}[m]
    for n in range(1,15):
        extra=(11*n+1)//2-(10*n+2)//3
        assert extra<=16+15
        if n<=7:
            assert extra<=16
    assert 40-16-(10*8+2)//3<=0
    assert 40-16-(10*15+2)//3<=-20


def crossing(tables,level,v):
    a,b=CROSS[v]
    cap=capacity(v,level)
    threshold=a*(capacity(v+1,level)+1)-b*cap
    best=-10**9
    for k in range(38,LIMIT[level]):
        for h in range(30,k+1):
            core=tables[v][h][0]
            if v==9:
                exterior=60 if k==h else 132
            else:
                exterior=252+40 if k==h else 504+40+33*(k-h)
            best=max(best,core+exterior)
    print(level,v,'max weighted upper',best,'needed',threshold,flush=True)
    assert best<threshold


def exclude():
    charges()
    narrow=intervals(0,40,1,4,5)
    middle=intervals(1,41,2,20,21)
    for v,table in ((9,narrow),(26,middle)):
        print('Crossing',v,'interior',[(k,d[0]) for k,d in table.items()],flush=True)
    counts=[0,0]
    for level in LIMIT:
        for v in range(START[level],39):
            if v in CROSS:
                crossing({9:narrow,26:middle},level,v)
                counts[1]+=1
            else:
                width=band_of(v)
                assert width==band_of(v+1)
                saved=max(EXPECTED[width][k-30]+12 for k in range(38,LIMIT[level]))
                assert capacity(v,level)+saved<=capacity(v+1,level)
                counts[0]+=1
    print('Same and changing count widths',counts,flush=True)
    assert counts==[107,6]
    return narrow


def packed_floor(t,j):
    """Independent segment DP. Even allow the first Byte header free."""
    row=[0]
    for stop in range(1,len(t)+1):
        best=10**9
        digits=True
        for start in range(stop-1,-1,-1):
            digits &= t[start].isdigit()
            n=stop-start
            cost=min((HEADER[4][j] if start else 0)+8*n,
                     HEADER[2][j]+(11*n+1)//2)
            if digits:
                cost=min(cost,HEADER[1][j]+(10*n+2)//3)
            best=min(best,row[start]+cost)
        row.append(best)
    return row[-1]


def check(level,v,t,r,extra,want):
    # The suffix uses only 0 and A. The raw byte before it is A5.
    assert t.endswith('亥') and r.endswith(b'\xba\xa5')
    suffix=''.join(data for m,data in extra)
    assert set(suffix)<=set('0A')
    assert all(list(offers(c,True))==[c.encode()] for c in set(suffix))
    assert len(r)-len(t)==LIMIT[level]
    if suffix:
        # Each final ASCII scalar uses at least one byte in either reader.
        # Exclude a longer C++ word reaching back across the cut.
        raw=r+suffix.encode()
        for i in range(len(r)-3,len(r)):
            for c in set(suffix):
                assert not any(i+n>len(r) for n,e in cpp_units(raw[i:i+4]).get(c,()))
    x0=tuple(a['bits'] for a in proofs(t,r))
    y0=window((t,r))[0][0,0]
    text,raw=t+suffix,r+suffix.encode()
    print(level,len(text),'scalars',len(raw),'bytes',flush=True)
    for tag,solver,ver,prices,target in (
        ('previous',solve,v+2,x0,want[0]),('paired',declared,v,y0,want[1])):
        costs=[]
        for j in range(3):
            p=solver(t,r,j)
            assert p.bits==prices[j]
            if tag=='paired':
                lead(t,p)
            segs=p.segments+tuple((p.segments[-1][0],m,d.encode()) for m,d in extra)
            bits=p.bits+packed_floor(suffix,j)
            costs.append(bits)
            if j==band_of(ver):
                assert bits==target and len(stream(ver,segs))==bits
                assert bits<=capacity(ver,level)
                image=render(text,raw,level,ver,segs)
                dest=OUT/f'{level}-{tag}'
                dest.with_suffix('.png').write_bytes(image)
                dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
                    f'{e} {m} {w.hex()}\n' for e,m,w in segs))
        assert all(costs[band_of(w)]>capacity(w,level) for w in range(1,ver))
        print(' ',tag,ver,costs,'spare',capacity(ver,level)-target,'both readers',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    narrow=exclude()
    _,t,r,_=narrow[39]
    check('L',9,'aaa'+('Ą€'*7)+'Ą'+t,b'aaa'+b'\xc0\x80'*7+b'\xc0'+r,(),(2197,1855))
    _,t,r,_=intervals(0,41)[41]
    check('M',9,'Ąa'+t,b'\xc0a'+r,(),(1735,1454))
    _,t,r,_=intervals(1,42)[42]
    check('Q',13,'Ą'+t,b'\xc0'+r,((1,'0'*82),),(2091,1933))
    _,t,r,_=intervals(1,39,2,47,49)[39]
    extra=((1,'0'*17),(2,'A'))*34+((1,'0'*10),)
    check('H',26,'Ą'+t,b'\xc0'+r,extra,(5025,4767))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
