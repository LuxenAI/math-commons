"""Least cost to discharge the extra BD left by a Shift JIS crossing."""
from mappings import alphabet
from onset import catalog
from prefix_join import identities, price_for_band
from shift_exit import rules


def initial():
    # Work physically forward. With ECI 20 still active, can the
    # pending base bytes disappear or the expanded side overtake?
    data=rules()[20]
    todo=[b'\xbd']
    seen=set(todo)
    while todo:
        q=todo.pop()
        assert q[0]>=128
        for x,y,_ in data:
            assert not y.startswith(q+x)
            if (q+x).startswith(y):
                r=(q+x)[len(y):]
                if r not in seen:
                    seen.add(r)
                    todo.append(r)
    assert seen=={b'\xbd',b'\xef\xbd\xbd'}
    # In scan order from the other end. A change needs at least one byte.
    return {b'\xbd':0,b'\xbd\xbd\xef':8}


def exclude(table,targets,band,cap):
    step=price_for_band(band)
    exact,longer,starts=table
    buckets=[[] for _ in range(cap+1)]
    seen=set()

    def add(q,e,m,t):
        if t<=cap and e:
            buckets[t].append((q,e,m))

    for q,(_,y,e,m,_) in starts:
        add(q,e,m,step(0,0,e,m,y))
    for paid,bucket in enumerate(buckets):
        while bucket:
            q,e,m=bucket.pop()
            if (q,e,m) in seen:
                continue
            seen.add((q,e,m))
            if e!=20 and q in targets:
                assert paid+targets[q]>cap,(q,e,paid)
            if q[0]<128:
                add(q[1:]+q[:1],e,m,paid)
            if paid+8>cap:
                continue
            for w in identities(q[::-1],True):
                y=w[::-1]
                add(q[len(y):]+y,26,4,paid+step(e,m,26,4,y))
            for n in range(1,min(3,len(q))+2):
                row=longer.get(q,()) if n>min(3,len(q)) else exact.get(q[:n],())
                for x,y,a,b,_ in row:
                    if not a or (a!=e and paid+32>cap):
                        continue
                    t=paid+step(e,m,a,b,y)
                    if t<=cap and len(q)+len(y)>len(x) and (q+y).startswith(x):
                        add((q+y)[len(x):],a,b,t)
    print('Band',band,len(seen),'states, recovery at least',cap+1,flush=True)


def verify():
    targets=initial()
    table=catalog(dict(alphabet()),-1)
    for b,cap in enumerate((119,138,140)):
        exclude(table,targets,b,cap)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
