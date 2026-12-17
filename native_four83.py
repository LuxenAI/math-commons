"""Exact counts and gains at completed peak four through 83 cells."""
from collections import Counter
from native_four_short import START, END, connect, search
from native_limit import table
from native_short import start, step


def parse(data):
    layers = [set() for _ in range(83)]
    for line in data.splitlines():
        if not line.startswith('state '):
            print(line)
            continue
        k,*q,p = map(int,line.split()[1:])
        layers[k].add((p,tuple(c for c in q if c)))
    print('States by meeting queue length',sorted(Counter(len(q) for p,q in layers[36]).items()))
    print('Layer-state pairs',sum(map(len,layers)))
    assert START in layers[0] and all(END in layer for layer in layers[-3:])
    return layers


def count(graph,labels):
    now = {(START,False):1}
    totals = []
    for edges in graph:
        add = Counter()
        for (u,hit),n in now.items():
            moves = [v for v,label,w in edges[u]]
            if not labels:
                moves = set(moves)
            for v in moves:
                add[v,hit or len(v[1])==4] += n
        now = add
        totals.append(now[END,True])
    assert not any(totals[:-3])
    print('Labelled' if labels else 'Unlabelled','paths',*totals[-3:])
    return tuple(totals[-3:])


def score(graph,b):
    row,last,x,y = start(b,b)
    now = {(START,False,row,last):x-y}
    best = []
    for edges in graph:
        after = {}
        for (u,hit,row,last),gain in now.items():
            for v,label,w in edges[u]:
                nr,nl,dx,dy = step(b,b,row,last,label)
                key = v,hit or len(v[1])==4,nr,nl
                if key not in after or after[key]<gain+dx-dy:
                    after[key] = gain+dx-dy
        now = after
        best.append(max((g for (u,hit,row,last),g in now.items() if u==END and hit),default=None))
    assert all(g is None for g in best[:-3])
    print('Band',b,'maximum gains',*best[-3:])
    return tuple(best[-3:])


def verify_graph(local,data):
    graph = connect(parse(data),local)
    print('Edges',sum(len(row) for edges in graph for row in edges.values()))
    loose = count(graph,False)
    exact = count(graph,True)
    gains = [score(graph,b) for b in range(3)]
    assert loose==(3150,66675,905660)
    assert exact==(162162,5983848,130766508)
    assert gains==[(-639,-611,-428),(-686,-656,-454),(-740,-708,-492)]
    assert all(max(row)<0 for row in gains)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    local = list(table())
    verify_graph(local,search(local,extended=True))
