"""A finite bit bound for all aligned native cells with no C++ lead cap."""
from collections import defaultdict
from functools import cache
from heapq import heappop, heappush
from pathlib import Path

from hanzi_bound import fraction
from native_limit import pages, table
from optimize import capacity

ROOT = Path(__file__).resolve().parent
SCALE = 10000
EXTRA = 3
START = (0,(ord('±'),),(15,31))
END = (0,(),None)
LEFT = 220000
RIGHT = 290000


def weights():
    values = {0:0}
    price = {}
    for line in (ROOT/'native_queue_weights.txt').read_text().splitlines():
        *key,v = map(int,line.split())
        if len(key)==1:
            values[key[0]] = v
        else:
            price[tuple(key)] = v
    assert (len(values),len(price))==(10773,56)
    assert price[15,31]+values[ord('±')]==SCALE*(463*43-143*45)
    return values,price


def join(left,right):
    if not left or not right:
        return 0
    e,a = left
    f,b = right
    same = (a==20)==(b==20)
    x = (28 if a==20 else 32) if same and (a==b or 31 in (a,b)) else 0
    y = (12+same*(14 if a==20 else 18)) if e==f else 0
    return SCALE*(463*y-143*x)


def combine(prev,k):
    e,b = k
    if prev and b==31 and prev[1]!=20:
        b = prev[1]
    x = 41 if b==20 else 45
    return (e,b),SCALE*(463*(x-2)-143*x)-join(prev,k)


def prepare(local):
    values,price = weights()
    fwd,back = defaultdict(list),defaultdict(list)
    largest = {}
    for p,c,r,t,e,m,w in local:
        out = tuple(x for x in (t&65535,t>>16) if x)
        a = pages(m,w)
        k = e,31 if len(a)==2 else a[0]
        inc = values[-r]-values[-p]-values[c]+sum(values[x] for x in out)
        fwd[p,c].append((r,out,k,inc))
        back[r,out].append((p,c,k,inc))
        largest[k] = max(inc,largest.get(k,inc))
    assert len(largest)==52

    @cache
    def h(suffix):
        return min(v-join(prev,suffix) for prev,v in price.items())

    @cache
    def step(prev,k,reverse):
        after,cost = combine(prev,k)
        if reverse:
            return after,cost+h(after)-h(prev)+EXTRA
        return after,cost+price[prev]-price[after]+EXTRA

    # Check both sets of inequalities against every possible local rule.
    for rev in (False,True):
        labels = [*price,None] if rev else list(price)
        low = min(step(u,k,rev)[1]-d for u in labels for k,d in largest.items())
        assert low>=1
        print('Reverse' if rev else 'Forward','minimum scaled increment',low)

    def edges(u,reverse):
        p,q,last = u
        if reverse:
            for i in range(len(q),max(-1,len(q)-3),-1):
                for r,c,k,d in back.get((p,q[i:]),()):
                    if not c and i:
                        continue
                    after,w = step(last,k,True)
                    yield (r,(c,)+q[:i] if c else (),after),w-d
        else:
            for r,out,k,d in fwd.get((p,q[0] if q else 0),()):
                after,w = step(last,k,False)
                yield (r,q[1:]+out,after),w-d
    return edges,h(None)


def reach(edges,reverse,initial,limit,cut):
    root = END if reverse else START
    d = {root:initial}
    todo = [(initial,root)]
    assert initial<limit
    while todo:
        z,u = heappop(todo)
        if z!=d[u]:
            continue
        for v,w in edges(u,reverse):
            if z+w<d.get(v,limit):
                d[v] = z+w
                heappush(todo,(z+w,v))
    # Every cheaper successor must already be included, even on zero output.
    for u,z in d.items():
        if reverse:
            assert u[:2] not in cut
        else:
            assert u[:2]!=END[:2]
        for v,w in edges(u,reverse):
            if z+w<limit:
                assert d[v]<=z+w
            elif not reverse:
                cut.add(v[:2])
    print('Suffix' if reverse else 'Prefix','threshold',limit//SCALE,
          'labels',len(d),'maximum lead',max(len(u[1]) for u in d))


def paired_floor(xmin, a, b, bound):
    """Least Y allowed by bY - aX >= bound, X >= xmin and Y = X mod 2."""
    def one(x):
        y = (bound+a*x+b-1)//b
        return y+(x-y)%2
    return min(one(xmin),one(xmin+1))


def grid():
    total = 0
    for level in 'LMQH':
        feasible = []
        for u in range(1,40):
            y = capacity(u,level)
            if u<10:
                y += 3*(y//25)
            for v in range(u+1,41):
                total += 1
                x = capacity(v-1,level)+1
                if y>=paired_floor(x,143,463,LEFT+RIGHT):
                    feasible.append((fraction(v,u),v,u))
        area,v,u = min(feasible)
        print(level,'area ceiling',1-area,'at',v,'to',u,
              'maximum drop',max(a-b for _,a,b in feasible))
    assert total==3120
    floor = paired_floor(capacity(39,'L')+1,143,463,LEFT+RIGHT)
    print('For 40-L, middle-price floor',floor,'gap over 22-L',floor-capacity(22,'L'))


def verify():
    edges,terminal = prepare(table())
    cut = set()
    reach(edges,False,0,LEFT*SCALE,cut)
    print('Forward cut keys',len(cut))
    reach(edges,True,terminal,RIGHT*SCALE,cut)
    n = capacity(40,'L')//13
    assert n==1819 and n*EXTRA<SCALE
    print('Disjoint exact cuts. 463Y - 143X >=',LEFT+RIGHT,'for up to',n,'cells')
    grid()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
