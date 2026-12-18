"""Fixed-input prices and threshold counts for all shortest peak-four texts."""
from collections import Counter
from csv import writer
from math import prod
from pathlib import Path

from core_encode import layout, shortest_layouts, solve
from core_family import attain, blocks, cover, expand, histogram, parser, step, version
from core_triple_curve import audit
from emit import render
from optimize import capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-four-all'
ROOT_WORD = (None,0,0,b'')


def validate(layouts):
    both = [expand(s) for s in layouts.values()]
    graphs = [blocks(s) for s in both]
    parse,valid = parser(graphs,expected=(209,11))
    count = 0
    for s,(t,graph) in zip(both,graphs,strict=True):
        assert t.count('∥')==1 and expand(layout(t))==s
        assert all(e not in (2,3,27) for row in s[:9] for c,e,m,w in row)
        count += cover(s,t,graph,parse,marked={8:1},expected_nodes=76)
        attain(s,t,valid)
    assert len(graphs)==3150 and count==740010
    print('3150 graphs, 76 reachable declaration states each,',count,'total choices')


def group(rows,prev):
    counts = Counter()
    samples = {}
    assert len({row[0] for row in rows})==len({row[-1] for row in rows})==1
    for row in rows:
        assert len(row[0])==len(row[-1])==1
        for options in row:
            data = {w[-1] for w in options}
            assert all(not a.startswith(b) for a in data for b in data if a!=b)
        # Histogram starts at a fresh declaration. Replace that charge
        # with the transition from the fixed preceding endpoint.
        start = row[0][0]
        delta = step(prev,start)[1]-step(ROOT_WORD,start)[1]
        total = 0
        for (n,p),(mult,labels) in histogram(row,sum(len(v)>1 for v in row)).items():
            key = n,p[1]+delta
            counts[key] += mult
            total += mult
            if key not in samples:
                words = [v[0] for v in row]
                for j,w in labels:
                    words[j] = w
                samples[key] = tuple(words)
        assert total==prod(len({x[-1] for x in v}) for v in row)
    return counts,samples


def convolve(layouts):
    counts = Counter({(0,0):1})
    samples = {(0,0):()}
    prev = ROOT_WORD
    assert len(set(layouts.values()))==len(layouts)==6*5*3*35
    for a,b,k,target in [(0,22,6,83),(22,43,5,10000),(43,56,3,61),(56,84,35,5616)]:
        rows = sorted({s[a:b] for s in layouts.values()})
        assert len(rows)==k
        piece,examples = group(rows,prev)
        prev = rows[0][-1][0]
        assert piece.total()==target
        nxt,paths = Counter(),{}
        for (n,d),mult in counts.items():
            for (m,y),other in piece.items():
                key = n+m,d+y
                nxt[key] += mult*other
                if key not in paths:
                    paths[key] = samples[n,d]+examples[m,y]
        counts,samples = nxt,paths
        print('Positions',a,'to',b-1,'raw choices',target,'cumulative buckets',len(counts))
    assert counts.total()==284338080000
    assert {n for n,d in counts}==set(range(159,178))
    assert min(d for n,d in counts)==2760
    return counts,samples


def census(counts):
    transitions = Counter()
    savings = Counter()
    exact = Counter()
    assert max(d for n,d in counts)+9<=capacity(26,'H')
    for (n,d),c in counts.items():
        levels = ''
        for level in 'LMQH':
            old,new = version(level,d+9),version(level,d)
            assert old-new in (0,1)
            if old>new:
                transitions[level,new] += c
                if d==capacity(new,level):
                    exact[level,new] += c
                levels += level
        savings[levels] += c
    print('Range at middle widths',min(d for n,d in counts),max(d for n,d in counts))
    print('Version reductions',sorted(transitions.items()))
    print('Exact fills',sorted(exact.items()))
    print('Overlap',sorted(savings.items()))
    print('Pairs saving at least one version',counts.total()-savings[''])
    print('Savings by pair and level',transitions.total())
    assert len(counts)==5084
    assert savings=={'':232839422186,'H':574102738,'L':21715498033,
                     'M':12475341485,'Q':16733715558}
    assert transitions.total()==51498657814
    assert exact=={('H',20):47327522,('L',12):2515953494,
                   ('M',14):1462646302,('Q',17):1974113397}
    assert sum(c for (n,d),c in counts.items() if n==159)==6196
    minima = [min(d for n,d in counts if n==r) for r in range(159,178)]
    assert minima==[2802,2789,2785,2772,2768,2764,2763,2762,2761,2760,
                    2768,2785,2802,2819,2836,2856,2876,2896,2951]
    print('Minimum middle price at 159 through 177 bytes',minima)
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f)
        sheet.writerow(['bytes','kanji_bits','byte_bits','inputs'])
        for (n,d),c in sorted(counts.items()):
            sheet.writerow([n,d,d+9,c])
    return sorted(exact)


def examples(counts,samples,levels):
    for level,v in levels:
        sizes = []
        for spare in range(9):
            cost = capacity(v,level)-spare
            n = min(size for size,d in counts if d==cost)
            sizes.append(n)
            path = samples[n,cost]
            text,raw,segs,prices = audit(path,peak=4)
            assert prices[1]==cost and len(raw)==n
            assert solve(text,raw,1).bits==cost
            assert path[8]==('∥',20,8,b'\x81a')
            marker = ('∥',20,4,b'\x81a')
            t,r,byte,other = audit(path[:8]+(marker,)+path[9:],peak=4)
            assert (t,r)==(text,raw)
            assert tuple(y-x for x,y in zip(prices,other,strict=True))==(3,9,7)
            assert version(level,other[1])==v+1 and version(level,cost)==v
            stem = f'{level}-{spare}'
            (OUT/f'{stem}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
            for label,qr,segments in [('byte',v+1,byte),('kanji',v,segs)]:
                image = render(text,raw,level,qr,segments)
                (OUT/f'{stem}-{label}.png').write_bytes(image)
        print(level,'bytes at margins zero through eight',sizes)
    print('All 36 version reductions verified in both readers')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    layouts = shortest_layouts(4)
    validate(layouts)
    counts,samples = convolve(layouts)
    examples(counts,samples,census(counts))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
