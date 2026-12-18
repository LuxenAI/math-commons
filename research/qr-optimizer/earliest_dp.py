"""Sharp onset of one-lead improvements. See EARLIEST.md."""
from collections import defaultdict
from functools import cache
from heapq import heappop, heappush

from block_floor import catalogue, native
from joint_floor import whole
from mappings import units
from optimize import HEADER, offers
from projection import SET
from queue_cost import inactive, read

# Last assignment, mode, unfinished C++ prefix, completed lead.
START = (15,13,b'','±')
END = (26,13,b'','')
INF = 10**9


def copyable(c,x):
    return any(e>0 for e,m in offers(c,True).get(x,()))


@cache
def rest():
    """When no completed scalar remains, match the current JS scalar."""
    table = defaultdict(list)
    for c,m,x in catalogue():
        for i in range(1,len(c.encode())):
            p = c.encode()[:i]
            result = read(26,p,x)
            if result and result[0].startswith(c):
                t,r = result
                if len(t)>1:
                    # A pending ASCII singleton cannot reach the UTF-8 ending.
                    assert len(t)==2 and t[1].isascii() and not r
                    continue
                table[p].append((c,26,m,x,r,''))
    return table


@cache
def moves(a,p,c):
    """One JS word with at most one completed scalar already pending."""
    if not c:
        assert a==26 and p
        return rest().get(p,())
    assert not c.isascii() and a!=25
    out = []
    for e in ((a,) if p else sorted(SET)):
        choices = list(native(c))
        if (not p or e==20) and e not in (2,25,30) and e in units(c):
            choices.append((4,units(c)[e]))
        for m,x in choices:
            z = read(e,p,x)
            if not z:
                continue
            t,r = z
            if len(t)>1 or sum(map(inactive,t))!=int(e==20 and bool(r)):
                continue
            assert not t or not t.isascii()
            assert not r or e in (20,26)
            out.append((c,e,m,x,r,t))
    return out


def graph(band,cap,metric=None):
    """Keep all paths that could reach alignment within a price or length cap."""
    assert metric in (None,'scalars','bytes','difference')
    first = 25+HEADER[13][band] if metric is None else 1+int(metric=='bytes')
    dist = {START:first}
    heap = [(first,START)]
    forward,back = defaultdict(list),defaultdict(list)
    while heap:
        d,v = heappop(heap)
        if dist[v]!=d or v==END:
            continue
        a,h,p,q = v
        for c,e,m,x,r,t in moves(a if p else 0,p,q):
            u = e,m,r,t
            assert t or r or u==END
            body = 13 if m!=4 else 8*len(x)
            price = body+12*(a!=e)+HEADER[m][band]*((a,h)!=(e,m))
            if metric is not None:
                price = 1 if metric=='scalars' else len(x)-int(metric=='difference')
            if d+price>cap:
                continue
            forward[v].append((price,u,c,x))
            back[u].append((v,price))
            if d+price<dist.get(u,INF):
                dist[u] = d+price
                heappush(heap,(d+price,u))
    tail = {END:0}
    heap = [(0,END)]
    while heap:
        d,v = heappop(heap)
        if d!=tail[v]:
            continue
        for u,price in back[v]:
            if d+price<tail.get(u,INF):
                tail[u] = d+price
                heappush(heap,(d+price,u))
    edges = {v:[(z,u,c,x) for z,u,c,x in row if u in tail and z+tail[u]+dist[v]<=cap]
             for v,row in forward.items() if v in tail}
    # All 7,117 native Hanzi are admitted on construction. Only now
    # test whether a JS word lacks an aligned declared spelling.
    assert all(copyable(c,x) for row in edges.values() for z,u,c,x in row)
    print('Retained edges',sum(map(len,edges.values())),'uncopyable 0')
    assert first+tail[START]==dist[END]
    return first,edges,tail


@cache
def copy(row,c,x,band):
    """Minimum prices for copying every JS word without changing its bytes."""
    values = []
    for e,m in offers(c,True)[x]:
        if e<=0:
            continue
        assert m in (4,8,13)
        start = min(d+12*(e!=a)+HEADER[m][band]*((e,m)!=(a,h)) for a,h,d in row)
        values.append((e,m,start+(8*len(x) if m==4 else 13)))
    low = min(d for _,_,d in values)
    return low,tuple((e,m,d-low) for e,m,d in values if d-low<12+HEADER[m][band])


def frontier(band,cap):
    y,edges,tail = graph(band,cap)
    x,first = copy(((0,0,0),),'”',bytes.fromhex('a1b1'),band)
    buckets = [{} for _ in range(cap+1)]
    buckets[y][START,first] = x
    seen,ends = {},{}
    for cost,row in enumerate(buckets):
        for key,aligned in row.items():
            if aligned<=seen.get(key,-1):
                continue
            seen[key] = aligned
            v,prices = key
            if v==END:
                ends[cost] = max(ends.get(cost,-INF),aligned-cost)
                continue
            for delta,u,c,raw in edges[v]:
                if cost+delta+tail[u]>cap:
                    continue
                step,next_row = copy(prices,c,raw,band)
                k = u,next_row
                new = buckets[cost+delta]
                if aligned+step>max(seen.get(k,-1),new.get(k,-1)):
                    new[k] = aligned+step
        row.clear()
    print('Band',band,'states',len(seen),'productive nodes',len(edges),'ends',len(ends))
    return ends


def bounds(band,cap):
    ends = frontier(band,cap)
    return min(ends),tuple(max(d for y,d in ends.items() if y<=limit)
                           for limit in (cap-37,cap-1,cap))


def verify():
    for c,m,x in catalogue():
        for e in SET:
            if whole(e,x)==c:
                assert (e,m) in offers(c,True)[x]
                assert e not in (15,26)
    for b,cap,want in [(0,1329,(1094,(-56,-18,20))),
                       (1,1457,(1168,(-64,-22,20))),
                       (2,1513,(1218,(-80,-36,8)))]:
        result = bounds(b,cap)
        print('Standalone minimum and upper gaps',result,flush=True)
        assert result==want


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
