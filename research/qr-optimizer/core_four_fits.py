"""Enumerate all shortest peak-four cores fitting 19-H via exact suffix costs."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from pathlib import Path

from core_bits import Edges, fee, mode, payload
from core_double import prices
from core_encode import exact_fits, shortest_layouts, solve
from core_scale import plan
from core_triple_curve import Programs, START, audit
from optimize import capacity
from parallel_reverse import backward, prepare

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-four-fits'


def paths(g,arcs):
    initial = {tuple(v[0] for v in s[:9]) for s in shortest_layouts(4).values()}
    head, = initial
    program = Programs(g,1)
    full, = program.fixed({0:(0,())},head).values()
    assert full[0]==233
    graph = []
    for layer in arcs[-74:]:
        options = defaultdict(list)
        for s,t in sorted(layer):
            for word in program.words(s,t):
                options[s].append((t,word))
        graph.append(options)

    @cache
    def transitions(i,s,hit,prev):
        if i==74:
            if not hit:
                return ()
            e,p,c = s
            assert not e and not p and c in '豈姣'
            end = ((c,26,8 if c=='豈' else 13,b'\xe6\xaf'),
                   ('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5'))
            cost, = program.fixed({prev:(0,())},end).values()
            return ((cost[0],end,None),)
        choices = []
        for t,word in graph[i].get(s,()):
            _,e,m,w = word
            label = mode(e,m)
            next_key = (i+1,t,hit or len(t[2])==4,label)
            cost = fee(program.h,prev,label)+payload(m,w)
            choices.append((cost,(word,),next_key))
        return tuple(choices)

    @cache
    def lower(key):
        if key is None:
            return 0
        return min((cost+lower(t) for cost,_,t in transitions(*key)),default=10**6)

    def extend(key,slack):
        if key is None:
            yield ()
            return
        for cost,words,t in transitions(*key):
            if cost+lower(t)<=slack:
                for rest in extend(t,slack-cost):
                    yield words+rest

    root = (0,START[:3],False,0)
    assert full[0]+lower(root)==2727
    result = [head+p for p in extend(root,capacity(19,'H')-full[0])]
    program.words.cache_clear()
    assert len(result)==81
    print('Complete word label paths through 2728',len(result))
    return result


def verify(arcs,g):
    OUT.mkdir(exist_ok=True,parents=True)
    found = {}
    for path in paths(g,arcs):
        assert all(m in (4,8,13) for c,e,m,w in path)
        t,r,segs = plan(path)
        assert len(t)==86
        found.setdefault((t,r),path)
    print('Texts, raw strings, pairs',len({t for t,r in found}),len({r for t,r in found}),len(found))
    assert len(found)==18 and len({t for t,r in found})==4 and len({r for t,r in found})==18
    assert found.keys()==exact_fits().keys()
    graphs = {i:(t,r,backward(t,r)) for i,(t,r) in enumerate(sorted(found))}
    valid = prepare(graphs)
    data = []
    counts = Counter()
    for i,(t,r,blocks) in graphs.items():
        low = prices(t,r,blocks,valid)
        text,raw,segs,costs = audit(found[t,r],peak=4)
        assert tuple(v[0] for v in exact_fits()[t,r])==found[t,r]
        assert tuple(solve(t,r,b).bits for b in range(3))==costs
        assert (text,raw)==(t,r) and low[1]==costs
        assert low[0]==tuple(x+y for x,y in zip(costs,(3,9,7),strict=True))
        counts[len(r),costs[1]] += 1
        a,b,c = costs
        data.append(f'{t}\t{r.hex()}\t{a}\t{b}\t{c}\n')
    raw = ''.join(data).encode('utf8')
    assert counts=={(171,2728):11,(172,2727):7}
    assert sha256(raw).hexdigest()=='202d7ad7128e8e04772fc18a89b5330b0edab144da747602bfbeaf1a16a3501f'
    print('Sizes and costs',sorted(counts.items()))
    print('Digest',sha256(raw).hexdigest())
    (OUT/'fits.tsv').write_bytes(raw)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from core_four_price import recover
    g = Edges()
    raw = recover(g,76)
    verify([{(s[:3],t[:3]) for s,t in layer} for layer in raw],g)
