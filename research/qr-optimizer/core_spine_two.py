"""Shortest core using an uncopyable word other than ∥ 8161, lead at most two."""
from functools import lru_cache
from itertools import groupby
from pathlib import Path

from core_bits import Edges
from core_encode import shortest_layouts
from core_floor import END, FIRST, MARK, copyable, js, key
from core_order import decode, moves
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, band_of, capacity

OUT = Path(__file__).resolve().parent/'out'/'core-spine-two'
OTHER = ('魲',20,4,b'\xee\xe3')
BEFORE = (20,b'\xe0','魲ﾎ')
AFTER = (20,b'\xe3','ﾎ瑁')
LAST = [('豈',26,8,b'\xe6\xaf'),('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5')]


def marker(g,excluded=frozenset({(MARK[0],MARK[3])})):
    @lru_cache(200000)
    def options(a,p,front):
        return frozenset((e if r else 0,r,t)
                         for c,e,m,w,t,r in g.choices(a,p,front)
                         if (c,w) not in excluded and not copyable(c,w))

    def marked(u,v):
        # If any parallel label qualifies, record this transition as marked.
        # Shortest paths are expanded back into every label below.
        a,p,q = u
        b,r,s = v
        assert s.startswith(q[1:])
        return (b,r,s[len(q[1:]):]) in options(a,p,q[:1])

    return marked


def distances(g,marked,back,steps):
    d = {key(0,b'',x)+b'\0':0 for x in (END if back else '±')}
    layer = list(d)
    for i in range(steps):
        nxt = []
        for k in layer:
            u = decode(k[:-1])
            for _,v in moves(g,u,back,True):
                if len(v[2])>2:
                    continue
                hit = k[-1] or (marked(v,u) if back else marked(u,v))
                z = key(*v)+bytes([hit])
                if z not in d:
                    d[z] = i+1
                    nxt.append(z)
        layer = nxt
    print('Reverse' if back else 'Forward','depth, states, marked',
          steps,len(d),sum(k[-1] for k in d),flush=True)
    return d


def trace(g,marked,d,k,back):
    u = decode(k[:-1])
    if not d[k]:
        yield (u,)
        return
    for _,v in sorted(set(moves(g,u,not back,True))):
        if len(v[2])>2:
            continue
        flag = marked(u,v) if back else marked(v,u)
        for hit in (0,1):
            z = key(*v)+bytes([hit])
            if (hit or flag)==k[-1] and d.get(z)==d[k]-1:
                for suffix in trace(g,marked,d,z,back):
                    yield (u,)+suffix


def shortest(g):
    assert END==set('豈姣')
    assert all(copyable(c,w) for c,_,_,w in [FIRST,*LAST,('姣',26,13,b'\xe6\xaf')])
    marked = marker(g)
    left = distances(g,marked,False,37)
    right = distances(g,marked,True,38)
    assert (len(left),len(right))==(488180,421709)
    meetings = set()
    for k in left:
        for hit in ((0,1) if k[-1] else (1,)):
            z = k[:-1]+bytes([hit])
            if z in right:
                meetings.add((left[k],right[z],decode(k[:-1]),k[-1],hit))
    assert meetings=={(37,38,(0,b'',q),1,0) for q in ('轸瘢','轸鍾')}
    paths = set()
    for i,j,u,f,h in sorted(meetings):
        a = list(trace(g,marked,left,key(*u)+bytes([f]),False))
        b = list(trace(g,marked,right,key(*u)+bytes([h]),True))
        print('Minimum scalars, cut, left and right trace counts',1+i+j+3,u,len(a),len(b))
        paths.update(x[::-1]+y[1:] for x in a for y in b)
    assert len(paths)==1860
    return paths


def choices(edges,u,v):
    a,p,q = u
    if not p and q and v==(0,b'',q[1:]+q[:1]):
        c = q[0]
        assert c not in AN
        yield from edges.copies[c]|{(c,26,4,c.encode())}
    for c,e,m,w,t,r in edges.graph.choices(a,p,q[:1]):
        if v==(e if r else 0,r,q[1:]+t):
            yield c,e,m,w


def diagram(edges,paths):
    start,end = (0,b'','±'),(0,b'','豈')
    assert all(len(p)==76 and p[0]==start and p[-1]==end for p in paths)
    steps = []
    for i in range(75):
        step = []
        for u,v in sorted({(p[i],p[i+1]) for p in paths}):
            labels = sorted(set(choices(edges,u,v)))
            assert labels and all(m in (4,8,13) for c,e,m,w in labels)
            if i==30:
                assert (u,v,labels)==(BEFORE,AFTER,[OTHER])
                assert not copyable(OTHER[0],OTHER[3])
            else:
                assert all(copyable(c,w) for c,_,_,w in labels)
            step.extend((u,v,label) for label in labels)
        steps.append(step)
    assert sum(map(len,steps))==242
    print('Queue paths, labeled interior arcs',len(paths),sum(map(len,steps)))
    print('Forced word at zero-based index 31',OTHER,BEFORE,AFTER)
    return [[(None,start,FIRST)],*steps,[(end,0,LAST[0])],[(0,1,LAST[1])],[(1,2,LAST[2])]]


def table(steps,paths):
    # Rebuild every label row on each shortest path and check the compact
    # product used by the direct encoder against the actual graph.
    layers = []
    for layer in steps:
        row = {}
        for u,v,label in layer:
            row.setdefault((u,v),[]).append(label)
        layers.append({k:tuple(sorted(words)) for k,words in row.items()})
    layouts = {}
    for path in paths:
        nodes = (None,*path,0,1,2)
        rows = tuple(layer[u,v] for layer,u,v in zip(layers,nodes[:-1],nodes[1:],strict=True))
        assert all(len({x[0] for x in r})==1 for r in rows)
        text = ''.join(r[0][0] for r in rows)
        assert text not in layouts
        layouts[text] = rows
    assert layouts==shortest_layouts(2)
    print('Encoder table matches all',len(layouts),'texts')


def minimum(steps,band):
    d = {(None,0,0):(0,())}
    for step in steps:
        nxt = {}
        for u,v,label in step:
            c,a,b,w = label
            for (s,e,m),(value,path) in d.items():
                if u!=s:
                    continue
                cost = len(w) if band is None else (
                    (8*len(w) if b==4 else 13) + 12*(a!=e) + HEADER[b][band]*((a,b)!=(e,m)))
                k = v,a,b
                candidate = value+cost,path+(label,)
                if k not in nxt or candidate<nxt[k]:
                    nxt[k] = candidate
        d = nxt
    return min(d.values())


def replay(path,stem,prices,versions):
    text = ''.join(c for c,_,_,_ in path)
    raw = b''.join(w for _,_,_,w in path)
    groups = groupby(path,key=lambda z:z[1:3])
    segs = [(e,m,b''.join(z[3] for z in row)) for (e,m),row in groups]
    assert ''.join(t for _,t in js([(m,e,w) for e,m,w in segs]))==text
    assert ''.join(whole(e,b''.join(w for _,_,w in row))
                   for e,row in groupby(segs,key=lambda z:z[0]))==text
    assert (len(text),len(raw))==(79,153)
    assert tuple(len(stream(v,segs)) for v in (1,10,27))==prices
    (OUT/f'{stem}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/f'{stem}-words.txt').write_text(
        ''.join(f'{c} {e} {m} {w.hex()}\n' for c,e,m,w in path),encoding='utf8')
    for level,v in versions.items():
        png = render(text,raw,level,v,segs)
        (OUT/f'{stem}-{v}-{level}.png').write_bytes(png)
    print(stem,'scalars, bytes, bits, verified versions',len(text),len(raw),prices,versions)


def check():
    edges = Edges()
    paths = shortest(edges.graph)
    steps = diagram(edges,paths)
    table(steps,paths)
    results = [minimum(steps,b) for b in (None,0,1,2)]
    minima = tuple(d for d,_ in results)
    assert minima==(153,2331,2487,2586)
    print('Separate minima at 79 scalars, bytes and three bit widths',minima)
    versions = {level:next(v for v in range(1,41)
                           if minima[1+band_of(v)]<=capacity(v,level)) for level in 'LMQH'}
    assert versions==dict(L=11,M=13,Q=16,H=18)
    OUT.mkdir(parents=True,exist_ok=True)
    replay(results[2][1],'middle',(2331,2487,2587),versions)
    replay(results[3][1],'wide',(2334,2488,2586),{'L':27})


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
