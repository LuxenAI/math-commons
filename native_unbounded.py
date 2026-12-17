"""Uncapped queue search for the unavoidable cost of a strict native shift."""
from collections import defaultdict
from heapq import heappop, heappush

from hanzi_bound import fraction
from native_limit import DOT, table
from optimize import capacity

OPEN = 0,(ord('±'),),15,13
EMPTY = 0,(),0,0


def rules(local):
    # When c is zero the matching JS scalar is implicit in the word.
    forward,back = defaultdict(list),defaultdict(list)
    for p,c,r,t,e,m,w in local:
        out = tuple(x for x in (t&65535,t>>16) if x)
        if c==ord('·') or (not c and w==DOT) or ord('·') in out:
            continue
        forward[p,c].append((r,out,e,m))
        back[r,out].append((p,c,e,m))
    return forward,back


def neighbors(rules,u,reverse):
    p,q,_,_ = u
    if reverse:
        for i in range(len(q),max(-1,len(q)-3),-1):
            for r,c,e,m in rules.get((p,q[i:]),()):
                if c:
                    yield r,(c,)+q[:i],e,m
                elif i==0:
                    yield r,(),e,m
    else:
        for r,out,e,m in rules.get((p,q[0] if q else 0),()):
            yield r,q[1:]+out,e,m


def cost(u,v,weights):
    a,h = u[-2:]
    b,k = v[-2:]
    same,change,split = weights
    if not a:
        return 0  # empty suffix
    return same*(h==k)+change*(a!=b)+split*(h==k and a!=b)


def reach(rules,reverse,limit,weights):
    root = EMPTY if reverse else OPEN
    d = {root:0 if reverse else weights[1]}
    todo = [(d[root],root)]
    assert todo[0][0]<limit
    while todo:
        z,u = heappop(todo)
        if z!=d[u]:
            continue
        for v in neighbors(rules,u,reverse):
            w = z+cost(u,v,weights)
            if w<d.get(v,limit):
                d[v] = w
                heappush(todo,(w,v))
    # Recheck closure at every retained label. A prefix that crosses
    # the cut need not have a unique or shortest predecessor.
    cut = set()
    for u,z in d.items():
        for v in neighbors(rules,u,reverse):
            w = z+cost(u,v,weights)
            if w<limit:
                assert d[v]<=w
            elif not reverse:
                cut.add(v[:2])
    print('Suffix' if reverse else 'Prefix',limit,'labels',len(d),
          'largest queue',max(len(v[1]) for v in d))
    return d,cut


def bound(graph,left,right,weights):
    print('Weights',*weights)
    front,cut = reach(graph[0],False,left,weights)
    assert all(v[:2]!=EMPTY[:2] for v in front)
    del front
    back,_ = reach(graph[1],True,right,weights)
    print('Forward cut',len(cut))
    assert cut.isdisjoint(v[:2] for v in back)
    print('Disjoint cuts, cost at least',left+right)


def ceilings():
    # X is repriced at least at middle widths to get a lower bound
    # from the largest version that the aligned plan failed to fit.
    for level in 'LMQH':
        feasible = []
        for u in range(1,40):
            for v in range(u+1,41):
                x = capacity(v-1,level)+1
                y = capacity(u,level)
                if u<10:
                    y += 3*(y//25)
                a = 43 if v-1>=27 else 41
                b = 31 if u>=27 else 29
                assert 7*a*12>=(a-b)*258 and 7*a*14>=(a-b)*301
                if 7*(a*y-b*x)>=(a-b)*(9600+14):
                    feasible.append((fraction(v,u),v,u))
        area,v,u = min(feasible)
        print(level,'area ceiling',1-area,'at',v,'to',u,'maximum drop',
              max(v-u for _,v,u in feasible))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    graph = rules(table())
    bound(graph,4500,5100,(91,258,301))
    bound(graph,22,26,(1,1,1))
    ceilings()
