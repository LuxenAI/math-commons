"""Every shortest peak-three core with 78 scalars and 151 raw bytes."""
from collections import Counter, defaultdict
from csv import writer
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path

from core_bits import Edges, MARK
from core_encode import shortest_layouts
from core_double import prices, upgrade
from core_floor import js
from core_order import shortest
from core_scale import plan, version_band
from core_triple_curve import Programs
from core_triple_price import END, START, restore, shortest_edges
from emit import render, stream
from joint_floor import whole
from optimize import capacity
from parallel_reverse import backward, prepare
from queue_cost import read

OUT = Path(__file__).resolve().parent/'out'/'core-triple-151'
BASE = dict(zip('LMQ',(11,13,16),strict=True))
BYTE = ('∥',20,4,MARK[-1])
DELTAS = 3,9,7
DIGEST = '8fcd666db8a49d30dc58dd7124081a50ac29bed8d859fac4de1d8c0b62cc04c0'


def routes(edges,basic):
    assert basic[8]==MARK and basic[7][1]!=20 and basic[-3][0]==END[2]
    row = [(START,[[w] for w in basic[:9]])]
    for layer in edges:
        row = [(v,slots+[words]) for s,slots in row for (u,v),words in layer.items() if s==u]
    assert len(row)==60
    for state,slots in row:
        assert state==END
        yield slots+[[w] for w in basic[-3:]]


def recover(program,options,spelling):
    row = {0:(0,())}
    for data,choices in zip(spelling,options,strict=True):
        nxt = {}
        program.extend(row,nxt,choices[data])
        row = nxt
    return min(row.values())


def catalog(g,edges,basic):
    programs = [Programs(g,b) for b in range(3)]
    cases = {}
    lengths = Counter()
    layouts = {}
    for slots in routes(edges,basic):
        text = ''.join(words[0][0] for words in slots)
        assert text not in layouts
        layouts[text] = tuple(tuple(words) for words in slots)
        options = []
        total = 0
        for words in slots:
            assert len({c for c,e,m,w in words})==1
            assert all(m in (4,8,13) for c,e,m,w in words)
            least = min(len(w) for c,e,m,w in words)
            total += least
            choices = defaultdict(list)
            for word in words:
                if len(word[3])==least:
                    choices[word[3]].append(word)
            options.append(choices)
        lengths[total] += 1
        if total!=151:
            continue
        for data in product(*(sorted(v) for v in options)):
            best = [recover(program,options,data) for program in programs]
            costs = tuple(d for d,p in best)
            paths = tuple(p for d,p in best)
            t,r,_ = plan(paths[1])
            assert (len(t),len(r))==(78,151) and (t,r) not in cases
            assert t.count('∥')==r.count(MARK[-1])==1
            assert r==b''.join(data)
            cases[t,r] = costs,paths
    assert lengths=={151:12,152:48}
    assert layouts==shortest_layouts()
    assert len(cases)==162 and len({t for t,r in cases})==12
    multiplicity = Counter(r for t,r in cases)
    assert Counter(multiplicity.values())=={1:98,2:28,4:2}
    print('Shortest routes by minimum bytes',sorted(lengths.items()))
    print('Pairs',len(cases),'raw strings',len(multiplicity),'texts',len({t for t,r in cases}))
    return dict(sorted(cases.items()))


def census(cases):
    lines = ''.join(f'{t}\t{r.hex()}\t{a}\t{b}\t{c}\n' for (t,r),((a,b,c),_) in cases.items())
    raw = lines.encode('utf8')
    assert sha256(raw).hexdigest()==DIGEST
    (OUT/'pairs.tsv').write_bytes(raw)
    print('Prices SHA-256',DIGEST)
    sums = tuple(sum(costs[b] for costs,_ in cases.values()) for b in range(3))
    assert sums==(398736,424044,441792)
    print('Price sums',sums)
    counts = Counter(costs[1] for costs,_ in cases.values())
    assert (counts[2592],counts[2599],counts[2600],counts[2672])==(8,10,0,4)
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['kanji_bits','byte_bits','pairs'])
        sheet.writerows((d,d+9,n) for d,n in sorted(counts.items()))
    expected = {'L':(33,15),'M':(160,147),'Q':(55,25)}
    savings = {}
    for level,v in BASE.items():
        cap = capacity(v,level)
        fits = tuple(sum(c for d,c in counts.items() if d+extra<=cap) for extra in (0,9))
        assert fits==expected[level]
        savings[level] = {k for k,(costs,_) in cases.items() if costs[1]<=cap<costs[1]+9}
        print(level,v,'fits Kanji and Byte',fits,'one version saved',len(savings[level]))
    assert len(set.union(*savings.values()))==53
    assert len(savings['L']&savings['Q'])==8
    assert sum(map(len,savings.values()))==61


def check_words(path,t,r,queries):
    text,raw,segs = plan(path)
    assert (text,raw)==(t,r)
    assert path[8] in (MARK,BYTE) and path[7][1]!=20 and path[9][1]!=20
    lead = []
    done = ''
    for e,items in groupby(path,key=lambda word:word[1]):
        block = list(items)
        old,p = done,b''
        for c,_,m,w in block:
            assert queries.setdefault((m,e,w),c)==c
            parts,p = read(e,p,w)
            done += parts
            assert t.startswith(done)
            lead.append(len(done)-len(lead)-1)
            assert p or lead[-1] or len(lead)==len(t)
        assert not p and done==old+whole(e,b''.join(w for _,_,_,w in block))
    assert done==t and lead[7]==1 and min(lead)==0 and max(lead)==3
    for (e,m),items in groupby(path,key=lambda word:word[1:3]):
        block = list(items)
        word = b''.join(w for _,_,_,w in block)
        s = ''.join(c for c,_,_,_ in block)
        assert queries.setdefault((m,e,word),s)==s
    return segs


def compare(cases):
    # An independent whole-segment reverse pass receives just text and raw.
    data = {i:(t,r,backward(t,r)) for i,(t,r) in enumerate(cases)}
    valid = prepare(data)
    queries = {}
    for i,(costs,paths) in enumerate(cases.values()):
        t,r,blocks = data[i]
        lower = prices(t,r,blocks,valid)
        assert lower[1]==costs and lower[0]==tuple(x+y for x,y in zip(costs,DELTAS,strict=True))
        for band,v in enumerate((9,10,27)):
            native = paths[band]
            byte = native[:8]+(BYTE,)+native[9:]
            a = check_words(byte,t,r,queries)
            b = check_words(native,t,r,queries)
            assert upgrade(a)==b
            assert len(stream(v,a))==lower[0][band] and len(stream(v,b))==lower[1][band]
    assert all(queries[key]==out for key,out in js(sorted(queries)))
    print('Checked all',len(cases)*6,'fixed-input prices and',len(queries),'word or segment readings')


def images(cases):
    for k in (2592,2599,2672):
        pair = next(key for key,(costs,paths) in cases.items() if costs[1]==k)
        t,r = pair
        costs,paths = cases[pair]
        p = paths[1]
        (OUT/f'{k}.txt').write_text(
            ''.join(f'{c} {e} {m} {w.hex()}\n' for c,e,m,w in p),encoding='utf8')
        for native,label in enumerate(('byte','kanji')):
            route = p if native else p[:8]+(BYTE,)+p[9:]
            text,raw,segs = plan(route)
            assert (text,raw)==pair
            least = costs if native else tuple(x+y for x,y in zip(costs,DELTAS,strict=True))
            for level,v in BASE.items():
                if not k<=capacity(v,level)<k+9:
                    continue
                first = next(i for i in range(1,41) if capacity(i,level)>=least[version_band(i)])
                assert first==v+1-native and len(stream(first,segs))==least[1]
                (OUT/f'{k}-{level}-{label}.png').write_bytes(render(t,r,level,first,segs))
                print(k,label,'verified',first,level,least[1],'bits')


def verify(g,edges,basic):
    OUT.mkdir(exist_ok=True,parents=True)
    cases = catalog(g,edges,basic)
    census(cases)
    compare(cases)
    images(cases)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    g = Edges()
    basic = shortest(g.graph,True)
    verify(g,restore(g,shortest_edges(g)),basic)
