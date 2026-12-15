"""Meet the two residuals at a declared noncopyable U+00B7."""
from collections import defaultdict
from heapq import heappush,heappop
from mappings import alphabet,units,HANZI,SHARED,clean


def build(old,rev):
    # Residual carries a stream id and an unmatched byte suffix.
    entries=set()
    for c,words in old.items():
        if ord(c)<128:
            continue
        for x in words:
            def add(y,e,m):
                if y:
                    entries.add((x[::rev],y[::rev],e,m))
            for e,y in units(c).items():
                add(y,e,4)
                if e==20 and len(y)==2:
                    add(y,e,8)
            add(HANZI.get(c),29,13)
            if rev==1:
                add(units(c).get(3),0,4)
    table=defaultdict(list)
    for x,y,e,m in entries:
        if x!=y and (x.startswith(y) or y.startswith(x)):
            table[0,0].append((x,y,e,m))
        table[1,x[0]].append((x,y,e,m))
        table[-1,y[0]].append((x,y,e,m))
    return table


def residual(s,r,x,y):
    # positive means expanded spelling is ahead
    if s>0:
        y=r+y
    else:
        x=r+x
    if x.startswith(y):
        return (-1 if len(x)>len(y) else 0),x[len(y):]
    if y.startswith(x):
        return 1,y[len(x):]


def dot_costs(old,rev,cap):
    table=build(old,rev)
    queue=[(0,0,b'',-1,0)]
    best={}
    saved={}
    while queue:
        price,s,r,e,m=heappop(queue)
        state=s,r,e,m
        if state in best:
            continue
        best[state]=price
        saved[s,r]=min(price,saved.get((s,r),cap+1))
        if r and r[0]<128:
            heappush(queue,(price,s,r[1:]+r[:1],e,m))
        if price+8>cap:
            continue
        extra=[]
        if r:
            for n in (2,3,4):
                z=(r*4)[:n]
                try:
                    c=z[::rev].decode('utf8')
                except UnicodeError:
                    continue
                if len(c)==1 and c not in old and clean(c):
                    extra.append((z,z,26,4))
        for x,y,a,b in table[s,r[0] if r else 0]+extra:
            if a==0 and e>0:
                continue
            step=8*len(y) if b==4 else 13
            if e!=a and a:
                step+=12
            if e!=a or m!=b:
                step+=16 if b==13 else 12
            if price+step>cap:
                continue
            v=residual(s,r,x,y)
            if v and v[0] and (*v,a,b) not in best:
                heappush(queue,(price+step,*v,a,b))
    print('Reached',rev,len(best),len(saved),flush=True)
    return saved


def extend(old,saved,rev,cap):
    g=[(x[::rev],y[::rev]) for c,y in SHARED.items() for x in old[c]]
    queue=[(p,s,r) for (s,r),p in saved.items()]
    while queue:
        p,s,r=queue.pop()
        if r and r[0]<128:
            rotated=s,r[1:]+r[:1]
            if saved.get(rotated,cap+1)>p:
                saved[rotated]=p
                queue.append((p,*rotated))
        if p+13>cap:
            continue
        for x,y in g:
            v=residual(s,r,x,y)
            if v and v[0] and saved.get(v,cap+1)>p+13:
                saved[v]=p+13
                queue.append((p+13,*v))
    print('Extended',rev,len(saved),flush=True)


def search(limit=152):
    old=dict(alphabet())
    # A G-only side must not reach a legal dot in either direction.
    # Charge at least one non-G unit on each side.
    maps=[]
    for rev in (1,-1):
        alone={(0,b''):0}
        extend(old,alone,rev,limit-41)
        for (s,r),p in alone.items():
            for x in old['·']:
                assert not residual(s,r,x[::rev],SHARED['·'][::rev])
        cap=limit-41-(32 if rev==1 else 20)
        saved=dot_costs(old,rev,cap)
        extend(old,saved,rev,cap)
        maps.append(saved)
    left,right=maps
    total=0
    for (s,r),cost in left.items():
        for x in old['·']:
            after=residual(s,r,x,SHARED['·'])
            if after:
                z,q=after
                tail=right.get((-z,q[::-1]))
                if tail is not None and cost+tail+41<=limit:
                    print('Meet',cost,tail,s,r.hex(),x.hex(),q.hex())
                    total+=1
    print('Meets',total)
    assert not total


if __name__=='__main__':
    search()
