"""Repeat a forced sequence of ECI changes inside a single Hanzi run."""
from collections import Counter
from csv import writer
from fractions import Fraction
from functools import cache
from pathlib import Path

from core_double import declared_prices
from core_encode import implicit_modes, layout, solve
from core_implicit import boundaries
from emit import render, stream
from mappings import PLAIN
from optimize import capacity, band_of, Plan
from parallel_reverse import backward, prepare
from projection import js

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-cycle'
SEED = ROOT/'core_cycle_seed.txt'
LOOP = '←∩℃⊥￥＄'
LAST = 455


@cache
def base(b):
    text,h = SEED.read_text(encoding='utf8').splitlines()
    raw = bytes.fromhex(h)
    assert text[:15]=='”±÷≤●♂■'+LOOP+'∠♀'
    assert raw[:30]==b''.join(PLAIN[c] for c in text[:15])
    a = solve(text,raw,b,declared_only=True)
    z = solve(text,raw,b)
    assert a.bits==(2731,2890,3014)[b] and z.bits==(1460,1538,1584)[b]
    assert b''.join(w for e,m,w in a.segments[:11])==raw[:30]
    assert z.segments[0]==(0,13,raw[:30])
    return text[15:],raw[30:],a.segments[11:],z.segments[1:]


def head(n):
    """Insert n additional scalars. Make each neighboring page different."""
    if not 4<=n<=LAST+1:
        raise ValueError('Extra scalars outside the certified range')
    k = (n-4)//10
    text = '”±÷≤●♂■'+LOOP*k+LOOP+'∠♀'
    pages = [15,30,30,30,28,30,28]+[30,30,28,30,30,30]*k+[30,30,28,30,30,28,30,20]
    # Insert obligatory copies on 29 first. Then use spare positions.
    must = {i for i in range(1,len(text)) if pages[i-1]==pages[i]}
    assert len(must)==4+4*k
    left = n-6*k-len(must)
    can = [i for i in range(1,len(text)) if i not in must]
    assert 0<=left<=len(can)
    chosen = must.union(can[:left])
    for i,(c,e) in enumerate(zip(text,pages,strict=True)):
        if i in chosen:
            yield c,29
        yield c,e


def sample(n,b):
    suffix,r,a,z = base(b)
    prefix = tuple(head(n))
    t = ''.join(c for c,e in prefix)
    assert len(t)==n+15
    segs = tuple((e,4 if b==0 and e==29 else 13,PLAIN[c]) for c,e in prefix)
    assert all(x[0]!=y[0] for x,y in zip(segs,segs[1:]))
    w = b''.join(x for _,_,x in segs)
    return t+suffix,w+r,segs+a,((0,13,w),)+z


def costs(n):
    return ((2843+41*n-(n-6*((n-4)//10)),3010+43*n,3142+45*n),
            (1460+13*n,1538+13*n,1584+13*n))


def first(prices,level):
    return next((v for v in range(1,41) if prices[band_of(v)]<=capacity(v,level)),41)


def encode(text,raw,level):
    """Recognize one of the 452 fixed pairs, then emit its minimum symbol."""
    n = len(text)-83
    if not isinstance(raw,bytes) or not 4<=n<=LAST or len(raw)!=162+2*n:
        raise ValueError('Outside the certified cycle family')
    d = costs(n)[1]
    u = first(d,level)
    b = band_of(u)
    t,r,_,z = sample(n,b)
    if (text,raw)!=(t,r):
        raise ValueError('Outside the certified cycle family')
    if len(stream(u,z))!=d[b]:
        raise ArithmeticError('Price mismatch')
    return u,Plan(d[b],z),render(t,r,level,u,z)


def images(n,level):
    c,d = costs(n)
    v,u = first(c,level),first(d,level)
    assert 1<=u<v<=40
    t,r,a,_ = sample(n,band_of(v))
    s,w,_,z = sample(n,band_of(u))
    assert (t,r)==(s,w)
    old,new = len(stream(v,a)),len(stream(u,z))
    assert (old,new)==(c[band_of(v)],d[band_of(u)])
    stem = f'{level}-{n}'
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/(stem+'.txt')).write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
    for label,segs,k in [('old',a,v),('new',z,u)]:
        (OUT/f'{stem}-{label}.png').write_bytes(render(t,r,level,k,segs))
        (OUT/f'{stem}-{label}.segments').write_text(
            ''.join(f'{e} {m} {x.hex()}\n' for e,m,x in segs),encoding='ascii')
    print('Verified',stem,len(t),'scalars',len(r),'bytes',v,'to',u,'bits',old,'to',new,flush=True)


def graphs():
    # The suffix and its choices never change. Check every new C++ window
    # in addition to the 83-word proof, including the seam at the first Byte.
    t,h = SEED.read_text(encoding='utf8').splitlines()
    suffix = layout(t)[15:]
    rows = {}
    for n in range(4,LAST+2):
        seq = tuple(((c,e,13,PLAIN[c]),) for c,e in head(n))
        assert all(implicit_modes(c,w)==(13,) for ((c,e,m,w),) in seq)
        rows[n] = seq+suffix
    boundaries(rows)
    # Build a union of actual block queries. Recompute the graphs later
    # instead of retaining all the individual C++ edges in memory.
    queries = set()
    for n in rows:
        t,r,_,_ = sample(n,1)
        graph = backward(t,r)
        queries.update((e,r[i:j]) for (j,p),edges in graph.items() for i,k,e in edges)
    print('Distinct declared block queries',len(queries),flush=True)
    return prepare({(e,r):('',r,{(len(r),1):[(0,0,e)]}) for e,r in sorted(queries)})


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    valid = graphs()
    table = []
    counts = Counter()
    best = {}
    for n in range(4,LAST+2):
        c,d = costs(n)
        t,r,a,z = sample(n,1)
        assert (len(t),len(r))==(83+n,162+2*n)
        low, = declared_prices(t,r,backward(t,r),valid,marked=())
        assert low==c,(n,low,c)
        for b,v in enumerate([9,10,27]):
            x,y,old,new = sample(n,b)
            assert (x,y)==(t,r)
            assert len(stream(v,old))==c[b]
            # The longest prefix can exceed the narrow count limit.
            # There d[0] is a lower bound and already above capacity.
            if b or n+15<256:
                assert len(stream(v,new))==d[b]
            else:
                assert d[b]>capacity(9,'L')
        for e in 'LMQH':
            v,u = first(c,e),first(d,e)
            if v>40:
                continue
            assert u<v
            counts[e] += 1
            area = Fraction((17+4*u)**2,(17+4*v)**2)
            item = area,n,v,u
            best[e] = min(best.get(e,item),item)
            table.append([n,len(t),len(r),e,v,u,c[band_of(v)],d[band_of(u)]])
    assert counts=={'L':452,'M':342,'Q':223,'H':154}
    assert all(first(costs(LAST+1)[0],e)==41 for e in 'LMQH')
    assert {e:x[1:] for e,x in best.items()}=={
        'L':(411,39,20),'M':(285,38,20),'Q':(171,37,20),'H':(118,37,20)},best
    print('Price comparisons',len(table),'by level',sorted(counts.items()))
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        write = writer(f,lineterminator='\n')
        write.writerow(['extra','scalars','bytes','level','declared_version','implicit_version','declared_bits','implicit_bits'])
        write.writerows(table)
    for e in 'LMQH':
        area,n,v,u = best[e]
        t,r,_,_ = sample(n,1)
        assert tuple(js(t,r)['implicit'])==costs(n)[1]
        print(e,'grid area saved %.4f%%' % float(100*(1-area)))
        images(n,e)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
