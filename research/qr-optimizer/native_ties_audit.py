"""Price the same inputs from right to left, including possible aligned ends."""
from collections import Counter,defaultdict
from csv import DictReader
from zipfile import ZipFile

from native_atlas import load
from native_cover import candidate
from native_limit import pages,table
from native_residue import potentials
from native_ties import BANDS,DATA,FILES
from optimize import band_of,capacity


def incoming():
    # Invert a cell by matching a suffix of the queue and appending
    # the consumed scalar on the left. A pending prefix is separate.
    states = candidate()
    rules = defaultdict(list)
    for p,c,r,t,e,m,w in table():
        rules[r,t].append((p,c,e,m,w))
    graph = defaultdict(list)
    for v in states:
        q = v&((1<<48)-1)
        n = (q.bit_length()+15)//16
        for size in range(min(n,2)+1):
            k = 16*(n-size)
            tail = q&((1<<k)-1)
            for p,c,e,m,w in rules[v>>48,q>>k]:
                if (tail and not c) or (tail>>32):
                    continue
                u = (p<<48)|(tail<<16)|c
                if u in states and u:
                    graph[v].append((u,e,m,pages(m,w),int(c==183)))
    assert sum(map(len,graph.values()))==1379
    graph[177].append((-1,15,13,(29,30),0))
    return graph


def price_graph(graph,i,j):
    # A maximal compatible Hanzi interval chooses its first forced
    # page. Zero means an all-ambiguous interval. A switch incurs a
    # new header. No bit counts or labels from the forward pass enter.
    states = [(0,0,0,0)]
    ids = {states[0]:0}
    net = []
    for v,prev,old,aligned in states:
        adj = []
        for u,e,m,choices,dot in graph[v]:
            f = choices[0] if len(choices)==1 else 0
            switch = m!=old or bool(f and aligned and f!=aligned)
            after = f if switch or f else aligned
            head = 12+4*(m==13)
            x = 13+(12+head+2*i)*switch
            y = 13+12*(e!=prev)+(head+2*j)*((e,m)!=(prev,old))
            key = (u,e,m,after) if u>=0 else (-1,0,0,0)
            if key not in ids:
                ids[key] = len(states)
                states.append(key)
            adj.append((ids[key],x,y,dot))
        net.append(adj)
    return net,ids[-1,0,0,0]


def count(graph,band,rows):
    i,j,a,b,floor = band
    net,end = price_graph(graph,i,j)
    h = potentials(net,end,a,b)
    assert h[0]==floor
    tests = defaultdict(list)
    # The first excluded run on either side would cost too much.
    ceiling = 0
    for (e,v),r in rows.items():
        u = int(r['minimum_version'])
        if (band_of(v-1),band_of(u))!=(i,j):
            continue
        y = int(r['minimum_bits'])
        x = capacity(v-1,e)+1
        ceiling = max(ceiling,b*y-a*(x+(y-x)%(2*j)))
        for length in range(5):
            for head in ([24,28] if length else [0]):
                dx,dy = [(13*length+head+2*k) if length else 0 for k in (i,j)]
                tests[y-dy].append((e,v,x-dx,length))
    assert ceiling=={(1,1):63705,(2,1):7454,(2,2):42156}[i,j]
    # Counters hold multiplicities by length and dot count.
    limit = max(tests)
    layers = [defaultdict(Counter) for _ in range(limit+1)]
    layers[0][0,0][0,0] = 1
    result = defaultdict(Counter)
    visits = complete = 0
    for y,layer in enumerate(layers):
        visits += len(layer)
        for (node,x),counts in layer.items():
            if node==end:
                complete += sum(counts.values())
                for e,v,t,k in tests.get(y,()):
                    if x>=t:
                        assert not k
                        result[e,v].update(counts)
            for dst,dx,dy,dot in net[node]:
                p,q = x+dx,y+dy
                if q<=limit and b*q-a*p+h[dst]<=ceiling:
                    dest = layers[q][dst,p]
                    for (n,m),num in counts.items():
                        dest[n+1,m+dot] += num
        layer.clear()
    print('Reverse bands',i,j,'graph',len(net),'labels',visits,'complete',complete,
          'selected',sum(sum(value.values()) for value in result.values()),flush=True)
    return result


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    targets = {k:{'minimum_version':u,'minimum_bits':y}
               for k,(_,_,u,y,_) in load().items() if u<k[1]}
    graph = incoming()
    result = {}
    for band in BANDS:
        result.update(count(graph,band,targets))
    with DATA.open(encoding='ascii') as inp:
        rows = {(r['level'],int(r['aligned_version'])):r for r in DictReader(inp)}
    assert len(rows)==102
    assert rows.keys()==result.keys()==targets.keys()
    for k,v in targets.items():
        assert all(int(rows[k][f])==q for f,q in v.items())
    with ZipFile(FILES) as z:
        for (e,v),counts in result.items():
            entries = Counter()
            for i in range(1,int(rows[e,v]['winning_inputs'])+1):
                text,raw = z.read(f'{e}-{v}-{i}.txt').decode('utf8').splitlines()
                assert len(raw)==4*len(text)
                entries[len(text),text.count('·')] += 1
            assert entries==counts
    print('All 102 length and dot histograms matched')


if __name__=='__main__':
    verify()
