"""Shortest two-version gains across all Model 2 levels. See FIRST_TWO.md."""
from collections import defaultdict
from heapq import heappop, heappush

import earliest
from one_area import normalized
from optimize import band_of, capacity

CASE = (
    '”±±÷≤●●♂♂｡癸聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯邯漯漯崖豈比亥',
    'a1b1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce99e9ce8dfcddea95bc0a4c0'
    'a4dbd69486c5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e3b69a7ccdd5cdd5baaabaaae4f0d1c2e6af94e4baa5',
    (1559,1733,1779), (1455,1621,1675), (('M',11,9),),
)


def potential(model,s,t):
    """Certify a lower bound on s*n - C + t*y for every complete walk."""
    x,y,rows = model
    rev = [[] for _ in rows]
    todo = []
    for u,(end,edges) in enumerate(rows):
        if end:
            heappush(todo,(0,u))
        for v,dx,dy in edges:
            weight = s-dx+t*dy
            assert weight>=0
            rev[v].append((u,weight))
    dist = {}
    while todo:
        d,v = heappop(todo)
        if v in dist:
            continue
        dist[v] = d
        for u,w in rev[v]:
            if u not in dist:
                heappush(todo,(d+w,u))
    # Check the actual certificate independently of how it was found.
    assert len(dist)==len(rows)
    for u,(end,edges) in enumerate(rows):
        if end:
            assert dist[u]==0 and not edges
        else:
            assert dist[u]==min(s-dx+t*dy+dist[v] for v,dx,dy in edges)
    lower = s-x+t*y+dist[0]
    print('Slope',s,'paired multiplier',t,'lower bound',lower,flush=True)
    return lower,dist


def near_limit(model,dist):
    """All 45-word intervals that could save two versions at 9-M."""
    x,y,rows = model
    assert 32*45-1162==278
    start = {(0,y):x}
    bound = capacity(10,'M')+1
    limit = capacity(9,'M')
    assert (bound,limit)==(1729,1456)
    count = 0
    for n in range(2,46):
        out = {}
        for (u,y),x in start.items():
            for v,dx,dy in rows[u][1]:
                a,b = x+dx,y+dy
                if b>limit or 32*n-a+b+dist[v]>32*45-(bound-limit):
                    continue
                key = (v,b)
                out[key] = max(out.get(key,0),a)
        start = out
        count += len(out)
    results = defaultdict(int)
    for (u,y),x in start.items():
        if rows[u][0]:
            results[y] = max(results[y],x)
    print('Kept labels',count,'prices near the limit',sorted(results.items()))
    assert min(y for y,x in results.items() if x>=bound)==1455
    assert results[1455]==1733


def ceilings():
    # Onset, gap and minimum-gap lengths from the referenced earlier checks.
    for e,dest,k0,short in zip('LMQH',(8,9,12,14),(39,41,42,39),
                               (58,46,53,489),strict=True):
        def candidates(m):
            # Copy middle to narrow or use one wide label per word.
            for v in range(dest,39):
                wide = band_of(v+1)==2
                upper = 64*m if wide else 86*m-2028
                if upper>capacity(v+1,e):
                    yield v
        at44,at45 = list(candidates(44)),list(candidates(45))
        print(e,'after copy bound through 44 and 45',at44,at45)
        assert at44==([9] if e=='M' else [])
        assert at45=={'L':[], 'M':[9], 'Q':[], 'H':[14]}[e]
        if e=='M':
            assert 32*44-1162<273 and 32*44-1162+20<273
        # Enumerate all lengths through 87 bytes and all destinations.
        possible = set()
        for m in range(45,88-k0):
            for k in range(k0,88-m):
                if k==k0 and m<short:
                    continue
                for v in range(dest,39):
                    if v not in candidates(m):
                        continue
                    if 40*m+8*k<=capacity(v+1,e):
                        continue
                    if v not in (9,26):
                        assert k<=42
                        if capacity(v+1,e)-capacity(v,e)>=158:
                            continue
                    possible.add((m,m+k,v))
        print(e,'through 87 bytes',sorted(possible))
        assert possible==({(45,87,9),(46,87,9)} if e=='M' else set())


def verify():
    model = normalized(1,0,float('inf'))
    x,y,rows = model
    size = len(rows),sum(len(r) for _,r in rows)
    print('Product vertices and edges',size)
    assert size==(16705,112645) and (x,y)==(43,41)
    assert potential(model,86,0)[0]==2028
    assert potential(model,64,0)[0]==927
    score,dist = potential(model,32,1)
    assert score==1162
    ceilings()
    near_limit(model,dist)
    earliest.OUT = earliest.OUT.parent/'first-two'
    earliest.OUT.mkdir(parents=True,exist_ok=True)
    assert len(CASE[0])==45 and len(bytes.fromhex(CASE[1]))==87
    earliest.check(*CASE)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
