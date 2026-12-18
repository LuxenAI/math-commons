"""Sharp area changes after replacing the last 80 characters."""
from fractions import Fraction
from functools import cache
from itertools import groupby

from core_cycle import ROOT, head, first
from core_cycle_bound import alphabet
from core_double import declared_prices
from core_floor import js as declared_js
from source_eci import single
from core_encode import implicit, implicit_modes
from emit import render, stream
from guess import agrees
from mappings import PLAIN
from optimize import band_of, capacity, Plan
from parallel_reverse import backward, prepare
from projection import js
from queue_cost import read

OUT = ROOT/'out'/'core-suffix'
CASES = {'L':(410,39,20),'M':(270,37,19),'Q':(183,38,20),'H':(133,39,21)}
BASE = (1418,1496,1542)
LIMIT = 454


@cache
def suffix():
    lines = (ROOT/'core_suffix.txt').read_text(encoding='utf8').splitlines()
    return tuple((c,int(e),int(m),bytes.fromhex(h)) for c,e,m,h in map(str.split,lines))


def group(rows):
    return tuple((e,m,b''.join(x[3] for x in part)) for (e,m),part in
                 groupby(rows,key=lambda r:r[1:3]))


@cache
def ending(b):
    route = implicit([(w,implicit_modes(c,w)) for c,e,m,w in suffix()],b)
    assert route and route.segments[0][1]==4
    assert agrees(b''.join(w for e,m,w in route.segments if m==4),-20)
    return route.segments


def sample(m,b):
    if not 19<=m<=LIMIT:
        raise ValueError('Outside the certified suffix family')
    prefix = tuple((c,e,13,PLAIN[c]) for c,e in head(m-15))
    t = ''.join(x[0] for x in prefix+suffix())
    w = b''.join(x[3] for x in prefix)
    r = w+b''.join(x[3] for x in suffix())
    return t,r,group(prefix+suffix()),((0,13,w),)+ending(b)


def encode(text,raw,level):
    m = len(text)-80
    prices = tuple(13*m+x for x in BASE)
    v = first(prices,level)
    b = band_of(v)
    t,r,_,segments = sample(m,b)
    if not isinstance(raw,bytes) or (text,raw)!=(t,r):
        raise ValueError('Outside the certified suffix family')
    if len(stream(v,segments))!=prices[b]:
        raise ArithmeticError('Price mismatch')
    return v,Plan(prices[b],segments),render(t,r,level,v,segments)


def bound():
    rows = suffix()
    t = ''.join(x[0] for x in rows)
    r = b''.join(x[3] for x in rows)
    assert (len(t),len(r),rows[0])==(80,156,('｡',20,4,b'\xa1'))
    assert [(e,n) for e in (3,20,26,32) for n in range(1,5) if single(e,r[:n])==t[0]]==[(20,1)]
    decoded = ''.join(x for _,x in declared_js([(mode,e,w) for e,mode,w in group(rows)]))
    assert decoded==t
    assert tuple(js(t,r)['implicit'])==(1402,1478,1522)
    for b,v in enumerate([9,10,27]):
        assert len(stream(v,ending(b)))==BASE[b]-16-2*b
    # C++ starts this declared suffix one scalar ahead with a partial E2.
    p,last,out = b'\xe2',20,'｡'
    for c,e,mode,w in rows:
        assert e==last or not p
        s,p = read(e,p,w)
        last,out = e,out+s
    assert out==t and not p
    assert len(stream(27,group(rows)))-12==3184
    for e,(_,old,new) in CASES.items():
        candidates = []
        for u in range(1,41):
            m = (capacity(u,e)-BASE[band_of(u)])//13
            if m<1:
                continue
            v = min(40,first((3184+45*m,)*3,e))
            candidates.append((Fraction((17+4*u)**2,(17+4*v)**2),v,u,m))
        ratio,v,u,m = min(candidates)
        assert (v,u)==(old,new)
        print(e,'minimum fraction',str(ratio),'at versions',v,u,'prefix length at most',m)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    bound()
    letters = alphabet()
    blocks = set()
    for m in range(19,LIMIT+1):
        t,r,a,_ = sample(m,1)
        assert all(c in letters for c in t[:m])
        pending,last,out = b'',0,[]
        for c,e in head(m-15):
            assert e!=last and not pending
            x,pending = read(e,pending,letters[c])
            out.append(x)
            last = e
        assert (last,pending,''.join(out))==(20,b'\xe2',t[:m]+'｡')
        graph = backward(t,r)
        blocks.update((e,r[i:j]) for (j,p),edges in graph.items() for i,k,e in edges)
    valid = prepare({(e,r):('',r,{(len(r),1):[(0,0,e)]}) for e,r in sorted(blocks)})
    for m in range(19,LIMIT+1):
        t,r,a,_ = sample(m,1)
        d, = declared_prices(t,r,backward(t,r),valid,marked=())
        n = m-19
        assert d==(3638+40*n+6*(n//10),3863+43*n,3184+45*m),(m,d)
        assert all(x>base+13*m for x,base in zip(d,BASE,strict=True))
        assert len(stream(27,a))==d[2]
    print('Verified explicit prices at',LIMIT-18,'prefix lengths')
    for e,(m,v,u) in CASES.items():
        t,r,a,z = sample(m,1)
        d = 3184+45*m
        assert capacity(v-1,e)<d<=capacity(v,e)
        lo = tuple(js(t,r)['implicit'])
        assert lo==tuple(x+13*m for x in BASE)
        j,p,png = encode(t,r,e)
        assert (j,p.bits,p.segments)==(u,lo[1],z)
        path = OUT/f'{e}-{m}'
        path.with_suffix('.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for lab,image,segs in [('old',render(t,r,e,v,a),a),('new',png,z)]:
            (OUT/f'{path.name}-{lab}.png').write_bytes(image)
            (OUT/f'{path.name}-{lab}.segments').write_text(
                ''.join(f'{eci} {mode} {w.hex()}\n' for eci,mode,w in segs),encoding='ascii')
        print('Verified',e,len(t),'scalars',len(r),'bytes',v,'to',u,'bits',d,'to',p.bits)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
