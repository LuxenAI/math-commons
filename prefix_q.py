"""Rule out 28-Q to 26-Q for the prefix extension with lead at most one."""
from collections import Counter, defaultdict
from heapq import heappop, heappush

from block_floor import SET, catalogue, whole
from earliest_dp import END, INF, START, copy, graph
from mappings import units
from optimize import AN, HEADER, capacity


def exterior():
    labels = Counter()
    for c,m,x in catalogue():
        for e in SET:
            if whole(e,x)==c:
                labels[e,m] += 1
                if m==8:
                    assert e==20 and units(c)[20]==x
    assert labels=={(20,8):6872,(29,13):7104,(30,13):114}
    assert all(units(c)[20]==c.encode() for c in AN)
    n = lambda k: HEADER[1][1]+(10*k+2)//3
    a = lambda k: HEADER[2][1]+(11*k+1)//2
    k = HEADER[8][1]+13
    h = HEADER[13][1]+13
    b = lambda t: HEADER[4][1]+8*t
    assert all(a(i)-a(0)<=n(i)+(i>7)*a(0) for i in range(1,15))
    assert n(8)==43 and n(15)==66
    assert [n(i) for i in range(1,4)]==[20,23,26]
    assert a(1)==21 and a(2)==26
    assert k==27 and h==31 and b(1)==28
    assert b(3)<k+min(n(1),a(1)) and b(6)<2*k+n(2)
    print('Exterior native identity counts',sorted(labels.items()))


def interior(limit):
    """Maximize a wide aligned copy's excess price under a middle Z limit."""
    first,edges,_ = graph(1,float('inf'))
    forward,reverse = defaultdict(list),defaultdict(list)
    for u,row in edges.items():
        for dy,v,c,word in row:
            start = int(u[:2]!=v[:2] and v[1]!=4)
            z = 2*dy-51*start
            assert z>0
            forward[u].append((z,dy+2*start,v,c,word))
            reverse[v].append((z,u))
    heap = [(0,END)]
    tail = {}
    while heap:
        d,v = heappop(heap)
        if v not in tail:
            tail[v] = d
            for z,u in reverse[v]:
                if u not in tail:
                    heappush(heap,(d+z,u))
    init = 2*first-51
    assert init==35 and init+tail[START]==1061
    dx,row = copy(((0,0,0),),'”',bytes.fromhex('a1b1'),2)
    buckets = [{} for _ in range(limit+1)]
    buckets[init][START,row] = dx-first-2
    seen,ends = {},{}
    for z,bucket in enumerate(buckets):
        for key,gain in bucket.items():
            if gain<=seen.get(key,-INF):
                continue
            seen[key] = gain
            u,row = key
            if u==END:
                ends[z] = max(ends.get(z,-INF),gain)
                continue
            for delta,wide,v,c,word in forward[u]:
                if z+delta+tail[v]>limit:
                    continue
                dx,nxt = copy(row,c,word,2)
                k = v,nxt
                dest = buckets[z+delta]
                value = gain+dx-wide
                if value>max(seen.get(k,-INF),dest.get(k,-INF)):
                    dest[k] = value
        bucket.clear()
    print('Minimum interior Z',min(ends),'distinct states',len(seen))
    return min(ends),ends


def verify():
    exterior()
    cap,old = capacity(26,'Q'),capacity(27,'Q')
    need = (old+1-cap-12+1)//2
    budget = 2*cap-51*need
    assert (cap,old,need,budget,cap-24*need)==(6032,6464,211,1303,968)
    least,ends = interior(budget-23)
    assert least==1061
    maximum = (2*cap-least-23)//51
    assert maximum==215
    for credit,charge,want in ((0,23,-4),(24,57,-36)):
        bound = budget-charge
        gain = max(g for z,g in ends.items() if z<=bound)
        upper = cap+2*maximum+gain+credit
        print('Join charge at most',credit,'interior limit',bound,
              'max gain',gain,'27-Q upper',upper,'capacity',old)
        assert gain==want and upper<=old


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
