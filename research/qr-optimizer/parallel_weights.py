"""Certify the minimum total absolute charge for every per-scalar cap."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from optimize import capacity
from parallel_counts import FILES, example, follow, graph, minimum, projected
from parallel_eleven import TARGETS as ELEVEN
from parallel_full import eci_blocks, live_scalar_graph
from parallel_limit import TARGETS as LIMIT
from parallel_reverse import prefix
from parallel_seam import TARGETS as SEAM
from parallel_seed import TARGETS as SEED

FAMILIES = {**FILES,'eleven':ELEVEN,'limit':LIMIT,'seed':SEED,'seam':SEAM}
VERTICES = [(9,250),(10,239),(11,230),(14,206),(17,191)]
LINES = [(349,11),(329,9),(318,8),(276,5),(191,0)]


def certify(rows,facets):
    # A row (g,d) means g <= dot(d,w) for every successful w.
    used = set()
    assert len(facets)==6
    for i,facet in enumerate(facets):
        scale = facet['scale']
        assert type(scale) is int and scale>0
        gain = 0
        pressure = Counter()
        for j,factor in facet['paths']:
            assert type(j) is int and j in rows and type(factor) is int and factor>0
            used.add(j)
            g,counts = rows[j]
            gain += g*factor
            for c,x in counts.items():
                pressure[c] += factor*x
        if i==0:
            assert gain==9*sum(map(abs,pressure.values()))==9*scale
            print(len(facet['paths']),'paths imply maximum absolute charge at least 9')
            continue
        extra = sum(max(0,abs(v)-scale) for v in pressure.values())
        a,b = LINES[i-1]
        assert (gain,extra)==(a*scale,b*scale)
        print(len(facet['paths']),'paths with divisor',scale,'imply total >=',a,'-',b,'* cap')
    assert used==set(rows)
    for i,(cap,total) in enumerate(VERTICES):
        assert max(a-b*cap for a,b in LINES)==total
        assert all(a-b*cap==total for a,b in LINES[max(i-1,0):i+1])


def verify():
    data = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf8'))
    weights = data['vertices']
    for w,(cap,total) in zip(weights,VERTICES,strict=True):
        assert all(len(c)==1 and type(v) is int for c,v in w.items())
        assert (max(map(abs,w.values())),sum(map(abs,w.values())))==(cap,total)
    paths = defaultdict(list)
    for i,p in enumerate(data['paths']):
        paths[p['case']].append((i,p['edges']))
    rows = {}
    tested = 0
    for family,table in FAMILIES.items():
        for tag,target in table.items():
            name = family+'/'+tag
            t,r = example(tag,'parallel_'+family+'.json')
            prefix(t,r)
            blocks = eci_blocks(t,r,live_scalar_graph(t,r))
            small,middle,_ = projected(blocks,r,len(t))
            assert small>capacity(9,'L') and middle>capacity(26,'L')
            edges = graph(t,r,blocks)
            end = len(r),len(t)
            for i,path in paths.pop(name,[]):
                cost,diff = follow(edges,end,path)
                rows[i] = target[-1]-cost,diff
            assert all(minimum(edges,end,w)==target[-1] for w in weights)
            tested += 1
            print(name,'all five lower bounds match',target[-1],flush=True)
    assert tested==52 and not paths and len(rows)==87
    certify(rows,data['facets'])
    print(tested*len(weights),'price checks and',len(rows),'paths verified with integers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
