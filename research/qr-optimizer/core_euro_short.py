"""Shortest core with an uncopyable word beyond 81 61 and EE E3, lead at most two."""
from collections import Counter, defaultdict
from functools import cache, lru_cache
from pathlib import Path

from core_bits import Edges
from core_encode import read_product
from core_floor import END, FIRST, copyable, js, key
from core_order import decode, moves
from core_scale import plan
from core_spine_two import LAST, choices
from emit import render, stream
from joint_floor import whole
from optimize import HEADER, capacity
from queue_cost import read

OUT = Path(__file__).resolve().parent/'out'/'core-euro-short'
EXCLUDED = {('∥',bytes.fromhex('8161')),('魲',bytes.fromhex('eee3'))}
EURO = ('€',20,13,bytes.fromhex('a2e3'))
OPEN = (0,b'','±')
CLOSE = (0,b'','豈')


def shortest(edges):
    g = edges.graph
    assert END==set('豈姣')
    assert all(copyable(c,w) for c,e,m,w in [FIRST,*LAST,('姣',26,13,b'\xe6\xaf')])

    @lru_cache(100000)
    def eligible(e,p,c):
        return {(a if r else 0,r,t) for x,a,m,w,t,r in g.choices(e,p,c)
                if (x,w) not in EXCLUDED and not copyable(x,w)}

    def step(s,back):
        for _,t in moves(g,s,back,True):
            if len(t[2])>2:
                continue
            (a,p,q),(b,r,z) = (t,s) if back else (s,t)
            assert z.startswith(q[1:])
            yield t,(b,r,z[len(q[1:]):]) in eligible(a,p,q[:1])

    def explore(goals,back,limit):
        # Split the two flag values into separate distance maps.
        d = [{key(0,b'',c):0 for c in goals},{}]
        frontier = [(z,0) for z in d[0]]
        for depth in range(1,limit+1):
            nxt = []
            for z,flag in frontier:
                for t,hit in step(decode(z),back):
                    h = flag|hit
                    k = key(*t)
                    if k not in d[h]:
                        d[h][k] = depth
                        nxt.append((k,h))
            frontier = nxt
        print('Reverse' if back else 'Forward','depth',limit,'unmarked and marked',
              len(d[0]),len(d[1]),flush=True)
        return d

    left = explore('±',False,39)
    right = explore(END,True,40)
    meetings = {(left[a][k],right[b][k],decode(k),a,b)
                for a,b in ((1,0),(0,1),(1,1)) for k in left[a].keys() & right[b].keys()}
    assert meetings=={(39,40,(0,b'',q),1,0) for q in ('憊摸','溏摸','蓍摸','鳞摸')}
    print('Only meetings',sorted(meetings))
    arcs = [set() for _ in range(79)]
    for back,d in enumerate((left,right)):
        todo = {(s,b if back else a) for _,_,s,a,b in meetings}
        for i in range(39+back,0,-1):
            prev = set()
            for s,h in todo:
                for t,hit in step(s,not back):
                    for flag in (0,1):
                        if (flag|hit)!=h or d[flag].get(key(*t))!=i-1:
                            continue
                        prev.add((t,flag))
                        if back:
                            arcs[79-i].add((s,t))
                        else:
                            arcs[i-1].add((t,s))
            todo = prev
        assert todo=={(CLOSE if back else OPEN,0)}
    assert sum(map(len,arcs))==281
    layers = [{(s,t):sorted(set(choices(edges,s,t))) for s,t in sorted(layer)}
              for layer in arcs]
    return [{(None,OPEN):[FIRST]},*layers,{(CLOSE,0):[LAST[0]]},
            {(0,1):[LAST[1]]},{(1,2):[LAST[2]]}]


def export(cases):
    return ''.join(f'{t}\t{r.hex()}\t{d}\t'+' '.join(f'{e},{m},{w.hex()}'
                   for c,e,m,w in path)+'\n'
                   for (t,r),(d,path) in sorted(cases.items())).encode('utf8')


def layouts(layers):
    assert len(layers)==83
    paths = [(None,'',(),1,1,0)]
    for i,layer in enumerate(layers):
        out = defaultdict(list)
        for (s,t),options in layer.items():
            labels = tuple(sorted(set(options)))
            raw = {w for c,e,m,w in labels}
            assert labels and len(labels)==len(options)
            assert len({c for c,e,m,w in labels})==1
            assert all(a==b or not a.startswith(b) for a in raw for b in raw)
            assert all(m in (4,8,13) and 1<=len(w)<=3 for c,e,m,w in labels)
            if i==19:
                assert (s,t,labels)==((0,b'','€¤'),(20,b'\xe3','¤｢'),(EURO,))
                assert not copyable(EURO[0],EURO[-1])
            else:
                assert all(copyable(c,w) for c,e,m,w in labels)
            out[s].append((t,labels,len(raw),min(map(len,raw))))
        paths = [(t,text+labels[0][0],rows+(labels,),pairs*n,words*len(labels),size+k)
                 for s,text,rows,pairs,words,size in paths
                 for t,labels,n,k in out[s]]
    assert all(t==2 and size==162 for t,_,_,_,_,size in paths)
    result = {text:rows for _,text,rows,_,_,_ in paths}
    assert len(result)==len(paths)==44506
    pairs = sum(n for _,_,_,n,_,_ in paths)
    words = sum(m for _,_,_,_,m,_ in paths)
    assert (pairs,words)==(86417496,2218733180)
    print(len(paths),'texts,',pairs,'pairs,',words,'label sequences, minimum 162 bytes per text')
    return result


def readers(layers):
    # Retain the open assignment run for C++ and the open segment for JS.
    # Neither reader depends on earlier closed runs after their outputs match.
    cpp = {None:{(0,b'','',b'','')}}
    web = {None:{(0,0,b'','')}}
    queries = {}

    def ask(e,m,w,c):
        assert queries.setdefault((m,e,w),c)==c

    for layer in layers:
        cnext = defaultdict(set)
        wnext = defaultdict(set)
        for (s,t),labels in layer.items():
            for c,e,m,w in labels:
                ask(e,m,w,c)
                for a,h,data,text in web[s]:
                    if (e,m)!=(a,h):
                        if data:
                            ask(a,h,data,text)
                        data,text = b'',''
                    wnext[t].add((e,m,data+w,text+c))
                for a,data,text,prefix,q in cpp[s]:
                    if e!=a:
                        assert not prefix
                        if data:
                            assert whole(a,data)==text
                        data,text = b'',''
                    add,r = read(e,prefix,w)
                    pending = q+add
                    assert pending.startswith(c)
                    z = pending[1:]
                    assert len(z)<=2
                    if isinstance(t,tuple):
                        assert t==(e if r else 0,r,z)
                    assert bool(r or z)==(t!=2)
                    cnext[t].add((e,data+w,text+add,r,z))
        cpp,web = cnext,wnext
    for a,h,data,text in web[2]:
        ask(a,h,data,text)
    for e,data,text,p,q in cpp[2]:
        assert not p and not q and whole(e,data)==text
    assert all(queries[key]==value for key,value in js(sorted(queries)))
    print('Validated all merged paths,',len(queries),'JS words or segments')


def delta(a,h,label,band):
    c,e,m,w = label
    body = len(w)*8 if m==4 else 13
    return body+12*(e!=a)+HEADER[m][band]*((a,h)!=(e,m))


def costs(layers,band):
    # Group by layer, destination, final assignment and mode and byte count.
    row = {None:{(0,0,0):0}}
    for layer in layers:
        nxt = defaultdict(dict)
        for (s,t),options in layer.items():
            for (a,h,n),price in row[s].items():
                for word in options:
                    _,e,m,w = word
                    z = e,m,n+len(w)
                    new = price+delta(a,h,word,band)
                    if z not in nxt[t] or new<nxt[t][z]:
                        nxt[t][z] = new
        row = nxt
    result = {}
    for (e,m,n),value in row[2].items():
        result[n] = min(result.get(n,value),value)
    assert set(result)==set(range(162,170))
    return [result[n] for n in sorted(result)]


def fits(layers):
    bound = capacity(19,'H')
    assert bound==2728

    @cache
    def next_words(i,s):
        return [(t,word) for (u,t),options in layers[i].items()
                if u==s for word in options]

    @cache
    def remaining(i,s,a,h):
        if i==len(layers):
            return 0
        return min(delta(a,h,x,1)+remaining(i+1,t,*x[1:3])
                   for t,x in next_words(i,s))

    cases = {}

    def visit(i,s,a,h,price,path):
        if price+remaining(i,s,a,h)>bound:
            return
        if i==len(layers):
            text,raw,segments = plan(path)
            assert len(text)==83 and len(raw)==162
            assert len(stream(19,segments))==price>capacity(18,'H')
            key = text,raw
            if key not in cases or (price,path)<cases[key]:
                cases[key] = price,path
            return
        for t,x in next_words(i,s):
            visit(i+1,t,*x[1:3],price+delta(a,h,x,1),path+(x,))

    visit(0,None,0,0,0,())
    assert len(cases)==64 and len({t for t,r in cases})==17 and len({r for t,r in cases})==59
    hist = Counter(d for d,path in cases.values())
    assert hist=={2720:3,2723:12,2725:3,2726:15,2727:13,2728:18}
    assert export(cases)==Path(__file__).with_name('core_euro_fits.tsv').read_bytes()
    print('19-H fits, 64 fixed pairs, 17 texts, 59 raw payloads',sorted(hist.items()))
    return cases


def verify():
    layers = shortest(Edges())
    assert layouts(layers)==read_product("core_template83.txt")
    readers(layers)
    prices = [costs(layers,b) for b in range(3)]
    assert prices==[[2553,2561,2572,2588,2599,2619,2639,2671],
                    [2720,2733,2750,2766,2783,2803,2823,2863],
                    [2830,2841,2856,2872,2887,2907,2927,2967]]
    print('Bit minima by width, for 162 through 169 bytes',prices)
    cases = fits(layers)
    OUT.mkdir(exist_ok=True,parents=True)
    for target in sorted({price for price,path in cases.values()}):
        path = min(p for d,p in cases.values() if d==target)
        text,raw,segs = plan(path)
        (OUT/f'{target}.png').write_bytes(render(text,raw,'H',19,segs))
        print('Verified 19-H',target,'bits',len(raw),'bytes')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
