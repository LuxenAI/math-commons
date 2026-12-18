"""A certificate with one previous-dot flag per reader, at unlimited lead."""
from collections import defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import product
from pathlib import Path

from native_limit import pages, table
from native_queue_bound import paired_floor
from hanzi_bound import fraction
from optimize import capacity

DOT = ord('·')
S = 100000
LEFT, RIGHT = 462000,538000
START = (0,(177,),(15,31),0)
END = (0,(),None,0)
ROOT = Path(__file__).resolve().parent


def certificate(path=ROOT/'native_context_weights.txt'):
    chars,labels,pre = {},{},{0:0}
    with path.open() as stream:
        a,b = map(int,next(stream).split())
        for line in stream:
            typ,*tokens = line.split()
            values = list(map(int,tokens))
            if typ=='p':
                p,w = values
                pre[p] = w
            elif typ=='l':
                e,z,i,o,w = values
                labels[(e,z),i,o] = w
            else:
                assert typ=='v'
                first,second,*group = values
                for c in group:
                    chars[c] = first,second
    assert (len(chars),len(pre),len(labels))==(10404,369,91)
    assert (a,b)==(391,1000) and pre[0]==0
    assert labels[(15,31),0,0]+chars[177][0]==S*(b*43-a*45)
    return a,b,chars,labels,pre


def prices(a,b):
    @cache
    def join(left,right):
        if not left or not right:
            return 0
        e,v = left
        f,w = right
        same = (v==20)==(w==20)
        x = (28 if v==20 else 32) if same and (v==w or 31 in (v,w)) else 0
        y = (12+same*(14 if v==20 else 18)) if e==f else 0
        return S*(b*y-a*x)

    @cache
    def extend(prev,k):
        e,w = k
        if prev and w==31 and prev[1]!=20:
            w = prev[1]
        x = 41 if w==20 else 45
        return (e,w),S*(b*(x-2)-a*x)-join(prev,k)
    return join,extend


def prepare(local,proof):
    a,b,chars,labels,pre = proof
    join,extend = prices(a,b)
    fwd,back = defaultdict(list),defaultdict(list)
    largest = {}
    special = []
    empty = []
    for p,c,r,t,e,m,w in local:
        # The empty-queue rule stands for producing and consuming the
        # same non-dot. Both flags are zero afterwards, even with no
        # residual characters to store.
        if p and c==t:
            if c:
                assert c!=DOT
                special.append((p,r,e,m,w))
            else:
                empty.append((p,r,e,m,w))
        out = tuple(x for x in (t&65535,t>>16) if x)
        z = pages(m,w)
        k = e,31 if len(z)==2 else z[0]
        u = int(c==DOT)
        v = int(out[-1]==DOT) if out else None
        if not c:
            assert not out and p
            v = 0
        # For each previous flag pair store the exact change of the
        # queue potential. Only the first output needs the old tail.
        val = []
        for i,o in product((0,1),repeat=2):
            d = pre[r]-pre[p]
            if c:
                d -= chars[c][i]
                if out:
                    d += chars[out[0]][o]
                    if len(out)==2:
                        d += chars[out[1]][int(out[0]==DOT)]
            val.append(d)
            if c or i==o:
                key = k,i,o,u,o if v is None else v
                largest[key] = max(d,largest.get(key,d))
        entry = k,u,tuple(val)
        fwd[p,c].append((r,out,entry))
        back[r,out].append((p,c,entry))
    assert sorted(special)==sorted(empty) and len(empty)==15
    assert len(back[0,()])==1 and back[0,()][0][1]==0

    @cache
    def h(last,i,o):
        return min(w-join(prev,last) for (prev,u,v),w in labels.items() if (u,v)==(i,o))

    @cache
    def step(last,key,rev):
        k,i,o,u,v = key
        new,w = extend(last,k)
        if rev:
            return new,w+h(new,i,o)-h(last,u,v)
        return new,w+labels[last,i,o]-labels[new,u,v]

    allkeys = {k for k,_,_ in labels}
    assert {k for k,*_ in largest}<=allkeys
    assert all(extend(s,k)[0] in allkeys for s in allkeys for k in allkeys)
    for rev in (False,True):
        if rev:
            checks = ((s,key,d) for key,d in largest.items() for s in (None,*allkeys))
        else:
            checks = ((s,key,d) for key,d in largest.items()
                      for s,i,o in labels if (i,o)==key[1:3])
        count = 0
        low = 10**18
        for s,key,d in checks:
            count += 1
            inc = step(s,key,rev)[1]-d
            assert inc>=0,(rev,s,key,inc)
            low = min(inc,low)
        print('Reverse' if rev else 'Forward','classes',len(largest),'checks',count,'minimum',low)

    def edges(state,rev):
        p,q,last,i = state
        o = int(q[-1]==DOT) if q else i
        if rev:
            for m in range(len(q),max(-1,len(q)-3),-1):
                for r,c,(k,u,val) in back.get((p,q[m:]),()):
                    if u!=i or (not c and m):
                        continue
                    before = (c,)+q[:m] if c else ()
                    for l in (0,1):
                        z = int(before[-1]==DOT) if before else l
                        new,w = step(last,(k,l,z,i,o),True)
                        yield (r,before,new,l),w-val[2*l+z]
        else:
            for r,out,(k,u,val) in fwd.get((p,q[0] if q else 0),()):
                after = q[1:]+out
                v = int(after[-1]==DOT) if after else u
                new,w = step(last,(k,i,o,u,v),False)
                yield (r,after,new,u),w-val[2*i+o]
    return edges,h(None,0,0)


def reach(edges,rev,initial,limit,cut):
    root = END if rev else START
    d = {root:initial}
    todo = [(initial,root)]
    assert initial<limit
    while todo:
        z,u = heappop(todo)
        if z!=d[u]:
            continue
        for v,w in edges(u,rev):
            if z+w<d.get(v,limit):
                d[v] = z+w
                heappush(todo,(z+w,v))
    # Check closure explicitly. The crossing test drops boundary
    # metadata, so an empty intersection still excludes a legal join.
    for u,z in d.items():
        if rev:
            assert u[:2] not in cut
        else:
            assert u[:2]!=END[:2]
        for v,w in edges(u,rev):
            if z+w<limit:
                assert d[v]<=z+w
            elif not rev:
                cut.add(v[:2])
    print('Reverse' if rev else 'Forward','threshold',limit//S,'labels',len(d),'peak',max(len(q)for _,q,_,_ in d))


def grid(a=391,b=1000,bound=LEFT+RIGHT):
    pairs = prior = kept = 0
    for level in 'LMQH':
        possible = []
        for u in range(1,40):
            y = capacity(u,level)
            if u<10:
                y += 3*(y//25)
            for v in range(u+1,41):
                pairs += 1
                x = capacity(v-1,level)+1
                old = paired_floor(x,143,463,510000)
                new = paired_floor(x,a,b,bound)
                prior += old<=y
                if y>=max(old,new):
                    possible.append((fraction(v,u),v,u))
        area,v,u = min(possible)
        kept += len(possible)
        print(level,'area ceiling',1-area,'at',v,'to',u,'maximum drop',
              max(r-s for _,r,s in possible),'survivors',len(possible))
    assert pairs==3120
    print('Pairs',pairs,'survivors before and after',prior,kept)
    for v in (39,40):
        y = paired_floor(capacity(v-1,'L')+1,a,b,bound)
        print('From',v,'L the middle floor is',y,'gap above 24-L',y-capacity(24,'L'))


def verify():
    proof = certificate()
    a,b = proof[:2]
    edges,terminal = prepare(table(),proof)
    cut = set()
    print('slope',a,b,'terminal',terminal)
    reach(edges,False,0,LEFT*S,cut)
    print('cut',len(cut))
    reach(edges,True,terminal,RIGHT*S,cut)
    print('Disjoint residuals.',b,'Y -',a,'X >=',LEFT+RIGHT)
    grid(a,b)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
