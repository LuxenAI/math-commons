"""Minimum paired price at K = 39 for a two-version drop at H."""
from pathlib import Path

from cuts import proofs
from emit import stream
from gap_savings import EXPECTED, intervals
from optimize import AN, HEADER, band_of, capacity, certify
from paired import first
from transfer_floor import window

OUT = Path('out/gap-h')


def packed(text,band,free_left,free_right):
    """Minimum over every partition with optional free boundary Byte headers."""
    row = [0]
    for stop in range(1,len(text)+1):
        best = 10**9
        alpha = digits = True
        for i in range(stop-1,-1,-1):
            alpha &= text[i] in AN
            digits &= text[i] in AN[:10]
            n = stop-i
            free = (free_left and i==0) or (free_right and stop==len(text))
            cost = 8*n+(0 if free else HEADER[4][band])
            if alpha:
                cost = min(cost,HEADER[2][band]+(11*n+1)//2)
            if digits:
                cost = min(cost,HEADER[1][band]+(10*n+2)//3)
            best = min(best,row[i]+cost)
        row.append(best)
    return row[-1]


def charges():
    # The first nine digits cost 30 bits. N17 takes 57 bits before its header.
    for m,body,limit in ((1,4,54),(2,6,52),(4,8,-56),(8,13,40),(13,13,32)):
        _,mid,wide = HEADER[m]
        assert 47*(body+wide)-49*(body+mid)==limit
    assert 47*12-49*12==-24
    for n in range(1,18):
        extra = (11*n+1)//2-(10*n+2)//3
        score = 94-2*(16+(10*n+2)//3)
        if n<=7:
            assert extra<=16
        if n<=14:
            assert extra<=31
        if n in (8,15,16):
            gain = (18 if n==8 else 35)-extra
            assert score-47*gain<=(2 if n==8 else -52)-41
        if n==9:
            assert score==2
        if n==17:
            assert score==-52


def lower():
    charges()
    # GAP_TWO.md leaves this one crossing when the excess is 39.
    for v in range(14,39):
        if v!=26:
            assert band_of(v)==band_of(v+1)
            assert capacity(v,'H')+EXPECTED[band_of(v)][9]+12<=capacity(v+1,'H')
    rows = intervals(1,39,2,47,49,parity=True)
    for (h,d),(score,t,r,y) in sorted(rows.items()):
        assert (score+49*y)%47==0 and score%2==d
        print('Gap',h,'parity',d,'score',score,'paired',y,'copy',(score+49*y)//47)
    assert set(rows)=={(h,d) for h in range(30,40) for d in range(2)}-{(30,1)}
    assert max(z[0] for (h,_),z in rows.items() if h<39)==94
    assert (rows[39,0][0],rows[39,1][0])==(2090,1649)
    x = capacity(27,'H')+1
    y = capacity(26,'H')
    need = 47*x-49*y
    short = 94+2*49*12+2*56+9*(40+56)
    assert short<need
    exterior = 49*12+2*56-24
    max_score = rows[39,0][0]+exterior
    first_y = (47*x-max_score+48)//49
    assert (x,y,need,max_score,first_y)==(5025,4768,2543,2766,4764)
    bottom = 47*x-49*first_y
    assert bottom==2739 and max_score-bottom<min(41,47,49)
    assert (x-first_y)%2==1 and rows[39,1][0]+exterior<bottom
    assert (max_score+49*y)//47<capacity(28,'H')
    print('Interior gap below 39 gives at most',short,'need',need)
    print('At price',first_y,'need odd score at least',bottom-exterior,
          'maximum',rows[39,1][0])
    print('Paired lower bound',first_y+1,flush=True)
    return rows[39,0]


def compact(t,r):
    n = '0'*9
    group = n+'A'+n
    chunks = ['A'+n]+[group]*7
    left = ''.join(x+y for x,y in zip(chunks,[*'€Ą€aaaa',''],strict=True))
    center = 'a'.join([group]*8)
    right = 'a'.join([group]*7+[n+'A'])
    prefix = left+'Ą'+center
    raw = bytes({'€':128,'Ą':192}.get(c,ord(c)) for c in prefix)
    return prefix+t+right,raw+r+right.encode()


def independent(t,r):
    # Price the core and every ASCII region separately.
    core = 'Ą'+t,b'\xc0'+r
    assert tuple(a['bits'] for a in proofs(*core))[2]==1641
    assert window(core)[0][0,0][1]==1521
    text,raw = compact(t,r)
    a,b = text.split(t)
    pieces = a.replace('Ą','€').split('€')+[b]
    assert len(pieces)==6 and all(s.isascii() for s in pieces)
    for j,want in ((1,3244),(2,3384)):
        body = sum(packed(s,j,i!=0,i!=5) for i,s in enumerate(pieces))
        assert body==sum(packed(s,j,False,False) for s in pieces)
        assert body+3*(12+20+8)==want
        print('Width',j,'ASCII',body,'with three extra declarations and Byte words',want)
    return text,raw


def verify():
    _,t,r,y = lower()
    assert (len(t),len(r),y)==(43,82,1493)
    text,raw = independent(t,r)
    assert (len(text),len(raw))==(503,542)
    OUT.mkdir(exist_ok=True,parents=True)
    print('Scalars',len(text),'bytes',len(raw),flush=True)
    for name,solver,ver,bits in (('previous',certify,28,5025),('paired',first,26,4765)):
        v,p,image = solver(text,raw,'H')
        assert (v,p.bits)==(ver,bits)
        assert len(stream(v,p.segments))==bits
        dest = OUT/name
        dest.with_suffix('.png').write_bytes(image)
        dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in p.segments))
        print(name,v,'bits',bits,'spare',capacity(v,'H')-bits,'both readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
