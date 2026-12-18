"""Sharp savings for every 182..224 ceiling. Read BOUND224.md.

Run implicit_v2.py, onset.py and frontier.py for preceding lemmas.
"""
from collections import defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import chain
from pathlib import Path

from mappings import alphabet,units,HANZI,SHARED,decode1,CODECS
from onset import catalog,step
from dot_starter import POINTS,ceiling,maximum_base
from frontier import maximum

LIMIT=224
BUDGET=523


def identities(q,rev):
    for n in range(2,5):
        z=(q*4)[:n]
        if decode1(z[::rev],'utf8'):
            yield z


def tail_floor(exact,rev):
    """Reverse a positive interval from its last step to the dot.

    Use the base stream as the leading side. Expand all tails cheaper
    than 80 bits. A contiguous final ECI 30 run has a prepaid header.
    """
    index=defaultdict(set)
    queue=[]
    dist={}

    def relax(r,e,m,v):
        key=(r,e,m)
        if v<dist.get(key,80):
            dist[key]=v
            heappush(queue,(v,r,e,m))

    for items in exact.values():
        for u,v,a,b,_ in items:
            x,y=u[::-1],v[::-1]
            index[y[0]].add((x,y,a,b))
            starts=[]
            if x.startswith(y) and len(x)>len(y):
                starts.append(x[len(y):])
            if len(x)==len(y)+2 and x[1:2]==y:
                starts.append(x[2:])
            for start in starts:
                assert a!=30
                relax(start,a,b,step(-1,-1,a,b,y))

    while queue:
        p,r,e,m=heappop(queue)
        if p!=dist[r,e,m]:
            continue
        assert not r.startswith(SHARED['·'][::-rev]),(rev,r,p)
        if r[0]<128:
            relax(r[1:]+r[:1],e,m,p)
        if p+8>=80:
            continue
        extra=((z,z,26,4) for z in identities(r,-rev))
        for x,y,a,b in chain(index[r[0]],extra):
            if a==0 and e!=0 or e==30 and a!=30:
                continue
            w=r+x
            if len(w)>len(y) and w.startswith(y):
                price=13 if a==30 else step(e,m,a,b,y)
                relax(w[len(y):],a,b,p+price)
    return len(dist)


@cache
def mask(x,y,a,rev):
    c=y[::rev].decode('euc_kr' if a==30 else CODECS[a or 3])
    allowed=sum(1<<e for e,z in units(c).items() if z==x[::rev])
    assert allowed
    return allowed


def sweep(old,rev):
    """Keep only paths for which 4Y-X can still be at most BUDGET."""
    exact,longer,initial=catalog(old,rev)
    tail_count=tail_floor(exact,rev)
    queue=[]
    best={}

    def push(r,e,m,hit,p,f,w,first):
        if f>BUDGET:
            return
        need=8*((len(r)+1)//2)
        if not hit:
            need=max(need,13+(28 if e!=30 else 0)+80)
        state=(r,e,m,hit,p,w,first)
        if p+need<=LIMIT and f<best.get(state,BUDGET+1):
            best[state]=f
            heappush(queue,(p,f,state))

    for r,(x,y,a,b,hit) in initial:
        assert not hit
        cost=step(-1,-1,a,b,y)
        push(r,a,b,False,cost,4*cost-24-8*len(y),mask(x,y,a,rev),b)

    terminals=set()
    while queue:
        p,f,state=heappop(queue)
        if f!=best[state]:
            continue
        r,e,m,seen,_,w,first=state
        if r[0]<128:
            push(r[1:]+r[:1],e,m,seen,p,f,w,first)
        if e==0 and not seen:
            continue
        extra=((z,z,26,4,False) for z in identities(r,rev))
        matched=(exact.get(r[:i],()) for i in range(1,min(len(r),3)+1))
        for x,y,a,b,hit in chain(longer.get(r,()),*matched,extra):
            if e==0 and a!=0:
                continue
            cost=step(e,m,a,b,y)
            q=p+cost
            least=f+4*cost-24-8*len(y)
            assert least>=f
            if q>LIMIT or least>BUDGET:
                continue
            word=r+y
            closed=len(word)<=len(x)
            if closed:
                if not ((hit or seen) and x.startswith(word)):
                    continue
            elif not word.startswith(x):
                continue
            new=mask(x,y,a,rev)
            debt=least+24*bool(w&new)
            if debt>BUDGET:
                continue
            if closed:
                terminals.add((q,3*q-debt,first,b,len(word)==len(x)))
            else:
                push(word[len(x):],a,b,seen or hit,q,debt,w&new or new,first)
    print('Direction',rev,'tail states',tail_count,'interval states',len(best),
          'terminals',len(terminals),flush=True)
    return terminals


def finish(terminals):
    assert min(p for p,*_ in terminals)==182
    for p,v,start,end,aligned in terminals:
        assert start==end==4 and aligned
        assert p in range(182,LIMIT+1,8) and v<=ceiling(p)
        for t in range(p,LIMIT+1):
            assert v+24*((t-p)//8)<=ceiling(t)
            assert p+v+32*((t-p)//8)<=maximum_base(t)
    # All omitted Byte scalar sizes and all possible ASCII neutral segments.
    for n in range(1,5):
        assert 24+8*n<=32*n and 24<=24*n
    for n in range(1,10):
        for p in (14+(10*n+2)//3,13+(11*n+1)//2):
            assert 8*n<=32*(p//8) and 8*n-p<=24*(p//8)
    for count in range(1,3):
        p=12+13*count
        assert 40*count<=32*(p//8) and 40*count-p<=24*(p//8)
    assert 12+13*3>LIMIT-182 and 14+(10*9+2)//3>LIMIT-182
    for t in range(182,LIMIT+1):
        assert 4*t-maximum_base(t)<=BUDGET+1
        assert 3*t-ceiling(t)<=BUDGET+1
    assert max(maximum(LIMIT),ceiling(LIMIT))==170
    print('Terminal prices and upper gains',sorted((p,v) for p,v,*_ in terminals))


def combined():
    """Check the exact whole-grammar savings envelope, including witnesses."""
    from optimize import certify
    from cuts import proofs
    from projection import floor
    dest=Path('out/224')
    dest.mkdir(parents=True,exist_ok=True)
    for p,text,h in POINTS:
        raw=bytes.fromhex(h)
        assert floor(text,raw,0)==p
        for flag in (False,True):
            v,plan,png=certify(text,raw,'M',flag)
            assert plan.bits==(p if flag else maximum_base(p))
            assert next(proofs(text,raw,flag))['bits']==plan.bits
            tag='expanded' if flag else 'base'
            (dest/f'{p}-{tag}.png').write_bytes(png)
    # These alternating-mode witnesses extend the pre-onset family.
    for p,t in [(193,'｢山海･川原･空｣'),(196,'｢山･川･海｣篇')]:
        r=b''.join(c.encode('shift_jis' if c in '｢･｣' else 'gb2312') for c in t)
        assert floor(t,r,0)==p
        for flag in (False,True):
            v,plan,_=certify(t,r,'M',flag)
            assert plan.bits==(p if flag else p+maximum(p))
            assert next(proofs(t,r,flag))['bits']==plan.bits
    curve={181:82,193:83,196:92,198:98,206:122,214:146,222:170}
    for t in range(182,225):
        assert max(maximum(t),ceiling(t))==max(y for x,y in curve.items() if x<=t)
    print('All 43 whole-grammar saving limits matched')
    print('Version 2-M upper base price',max(LIMIT+maximum(LIMIT),maximum_base(LIMIT)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    old=dict(alphabet())
    for c in old:
        if not c.isascii():
            assert all(x!=c.encode() for e,x in units(c).items() if e!=26)
        if c in HANZI:
            assert HANZI[c]==units(c)[29]
    finish(sweep(old,1)|sweep(old,-1))
    combined()
