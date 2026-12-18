"""All fixed-input minima for 78-scalar peak-three cores."""
from collections import Counter, defaultdict
from csv import writer
from hashlib import sha256
from itertools import product
from pathlib import Path

from core_encode import layout, shortest_layouts, solve
from core_family import attain, blocks, cover, expand, parser, version
from core_scale import plan
from core_triple_151 import DIGEST
from emit import render, stream
from optimize import capacity

OUT = Path(__file__).resolve().parent/'out'/'core-triple-short'


def validate(layouts):
    rows = [expand(s) for s in layouts.values()]
    graphs = [blocks(s) for s in rows]
    parse,valid = parser(graphs,expected=(178,12))
    count = 0
    for s,(t,graph) in zip(rows,graphs,strict=True):
        assert expand(layout(t))==s and t.count('∥')==1
        assert all(e not in (2,3,27) for row in s[:9] for c,e,m,w in row)
        count += cover(s,t,graph,parse,marked={8:1},expected_nodes=69)
        attain(s,t,valid)
    assert len(graphs)==60 and count==11029
    print('60 graphs with 69 reachable states each and',count,'outgoing choices in total')


def catalog(layouts):
    prices = {}
    adjacent = 0
    streams = 0
    for t,slots in layouts.items():
        assert all(len(slots[j])==1 for j in (0,77))
        for i,words in enumerate(slots):
            assert all(c==t[i] for c,e,m,w in words)
            assert all(not a[-1].startswith(b[-1]) for a in words for b in words if a[-1]!=b[-1])
            if len(words)>1 and len(slots[i+1])>1:
                assert len(slots[i-1])==len(slots[i+2])==1
                adjacent += 1
        # Brute force the product of all labels, independent of local pricing.
        by_raw = defaultdict(list)
        for path in product(*slots):
            text,raw,segs = plan(path)
            assert text==t
            by_raw[raw].append(tuple(segs))
            streams += 1
        for raw,options in by_raw.items():
            costs = []
            for b,v in enumerate((9,10,27)):
                least = min(len(stream(v,q)) for q in options)
                direct = solve(t,raw,b)
                assert least==direct.bits==len(stream(v,direct.segments))
                assert direct.segments in options
                costs.append(least)
            prices[t,raw] = tuple(costs)
    print('Adjacent choices on',adjacent,'of 60 routes')
    print('Label combinations',streams,'fixed pairs',len(prices))
    assert (len(prices),adjacent,streams)==(2592,8,7514)
    return dict(sorted(prices.items()))


def census(prices):
    counts = Counter()
    drops = Counter()
    fills = Counter()
    keys = []
    for (t,r),(a,d,b) in prices.items():
        assert a>capacity(9,'L') and d+9<=capacity(26,'H')
        counts[len(r)] += 1
        if len(r)==151:
            keys.append(f'{t}\t{r.hex()}\t{a}\t{d}\t{b}\n')
        levels = ''
        for level in 'LMQH':
            old,new = (version(level,d+k) for k in (9,0))
            assert old-new in (0,1)
            if old>new:
                levels += level
                drops[level,new] += 1
                if capacity(new,level)==d:
                    fills[level,new] += 1
        drops[levels] += 1
    assert sha256(''.join(keys).encode('utf8')).hexdigest()==DIGEST
    print('Raw sizes',sorted(counts.items()))
    print('Version reductions by level and version',sorted((k,v) for k,v in drops.items() if type(k) is tuple))
    print('Exact fills',sorted(fills.items()))
    print('Overlapping savings',sorted((k,v) for k,v in drops.items() if type(k) is str))
    print('Price ranges',[(min(v),max(v)) for v in zip(*prices.values())])
    assert counts=={151:162,152:1080,153:990,154:324,155:36}
    assert drops=={'':2142,'L':88,'LQ':16,'M':162,'Q':184,
                   ('L',11):104,('M',13):162,('Q',16):200}
    assert fills=={('L',11):16,('M',13):27,('Q',16):35}
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f)
        sheet.writerow(['text','raw_hex','narrow','middle','wide'])
        for (t,r),p in prices.items():
            sheet.writerow([t,r.hex(),*p])


def images(prices):
    # Each example uses the fewest raw bytes at this price among all
    # shortest cores. At 151 and 152 bytes this also holds at any length.
    for level,v in [('L',11),('M',13),('Q',16)]:
        sizes = []
        for spare in range(9):
            target = capacity(v,level)-spare
            n,t,r = min((len(r),t,r) for (t,r),p in prices.items() if p[1]==target)
            sizes.append(n)
            choice = solve(t,r,1)
            marker = (20,8,b'\x81a')
            assert choice.bits==target and choice.segments.count(marker)==1
            k = choice.segments
            b = tuple((20,4,w) if (e,m,w)==marker else (e,m,w) for e,m,w in k)
            stem = f'{level}-{spare}'
            (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
            for label,qr,plan,delta in [('byte',v+1,b,9),('kanji',v,k,0)]:
                assert len(stream(qr,plan))==target+delta
                assert capacity(qr-1,level)<target+delta<=capacity(qr,level)
                image = render(t,r,level,qr,plan)
                (OUT/f'{stem}-{label}.png').write_bytes(image)
        assert sizes[0]==151+(level=='Q')
        print(level,'bytes for spare bits zero to eight',sizes)
    print('All 27 version reductions passed both readers')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    layouts = shortest_layouts()
    validate(layouts)
    prices = catalog(layouts)
    census(prices)
    images(prices)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
