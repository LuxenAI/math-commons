"""Enumerate every affordable C entry and exclude cheaper joins for d<=3."""
from collections import defaultdict
from functools import lru_cache
from math import inf

from larger import tables, TMP
from mappings import SHARED, units
from optimize import HEADER
from pair_l import catalogue, DOT
from prefix_join import exclude
from round_price import arcs, charge, N, passes


def entries(rules,wrap,limit,budget=3,*,edges_for=arcs):
    """Recover all rotated words under the cap, including non-minimal parses."""
    trace={}
    passes(rules,wrap,limit,budget,trace=trace,edges_for=edges_for)
    if not trace:
        return {}
    history=trace['history']
    by=defaultdict(list)
    for x,y,d in trace['moves']:
        by[y].append((x,d))

    @lru_cache(None)
    def parse(n,c,i,j,d,left):
        assert history[n][c][i][j,d]<=left
        out={}
        def put(u,v,k):
            if k<=left and k<out.get((u,v),inf):
                out[u,v]=k
        if not n:
            if i<N:
                put(bytes([c]),b'',0)
            else:
                for x,e in by[c]:
                    if e!=d:
                        continue
                    states={i-N}
                    for a in x:
                        states={v for u,v in edges_for(a,wrap) if u in states}
                    if j-N in states:
                        put(b'',x,charge(c))
        else:
            prev=history[n-1]
            price=charge(c)
            for x,e in by[c]:
                if e>d:
                    continue

                def lower(h,b,delta):
                    """Matrix minimum needed for the remaining letters."""
                    if h==len(x):
                        return 0 if b==j and delta==0 else inf
                    return min((w+lower(h+1,l,delta-t) for (l,t),w
                                in prev[x[h]].get(b,{}).items() if t<=delta),default=inf)

                def join(h,b,delta,remain,u,v):
                    if h==len(x):
                        if b==j and delta==0:
                            put(u,v,left-remain)
                        return
                    for (l,t),w in prev[x[h]].get(b,{}).items():
                        if t>delta or w>remain:
                            continue
                        least=lower(h+1,l,delta-t)
                        if w+least>remain:
                            continue
                        sub=parse(n-1,x[h],b,l,t,remain-least)
                        for (r,g),val in sub.items():
                            join(h+1,l,delta-t,remain-val,u+r,v+g)

                join(0,i,d-e,left-price,b'',b'')
        assert out and min(out.values())==history[n][c][i][j,d]
        return out

    final={}
    for n,h in enumerate(history):
        for c,e in trace['roots']:
            # With a finite cap the caller separately excludes smaller d.
            # Without one the matrices collapse the d coordinate to zero.
            target=0 if budget is None else budget-e
            for i in range(N):
                if h[c].get(i,{}).get((i+N,target),inf)>limit-8:
                    continue
                for (u,v),k in parse(n,c,i,i+N,target,limit-8).items():
                    if k+8<final.get(v+u,inf):
                        final[v+u]=k+8
    print('Split' if wrap else 'Intact',len(final),'queues, minimum',min(final.values(),default=inf),flush=True)
    parse.cache_clear()
    return final


def predecessors(q):
    """All observed S endings through the given cap."""
    if DOT in q:
        assert q.count(DOT)==1 and not q.startswith(b'\xa4')
        z,rest=q.split(DOT)
        if not rest:
            return {z},0
        assert rest==b'\x7d'
        # The one ASCII byte after the dot was rotated to the back.
        return {rest+z},8
    assert len(q)==5 and q[0]==0xa4
    assert min(q)>=128 and q[3:]==SHARED['”']
    assert {c for c,y in SHARED.items() if y==q[3:]}=={'”'}
    assert {x for x in units('”').values() if x.endswith(b'\xa1')}=={b'\xa1'}
    first,=[c for c,w in SHARED.items() if w==q[1:3]]
    return set(units(first).values()),26


def verify():
    TMP.mkdir(exist_ok=True)
    path=TMP/'third-transitions.txt'
    tables(path)
    _,pages=catalogue(path)
    limits=(360,380,384)
    # First opening with data, one S dot and one C opening are compulsory.
    costs=[]
    for band,total in enumerate(limits):
        first=12+min(HEADER[13][band]+13,HEADER[4][band]+16)
        reserved=24+HEADER[13][band]+13+HEADER[4][band]
        costs.append((total-reserved,first))
    cap=max(n-first for n,first in costs)
    assert cap==262
    intact=entries(pages[22],False,cap)
    split=entries(pages[22],True,cap)
    assert not intact.keys()&split.keys()
    for band,(room,first) in enumerate(costs):
        allowed={}
        count=0
        for q,c in (intact|split).items():
            if c+first>room:
                continue
            count+=1
            pending,extra=predecessors(q)
            for x in units('·').values():
                for z in pending:
                    key=x+z
                    allowed[key]=max(allowed.get(key,-1),room-c-extra)
        print('Band',band,count,'entries',len(allowed),'pre-dot queues',flush=True)
        exclude(allowed,(117,129,131)[band],band)
        print('Full price at least',limits[band]+1,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
