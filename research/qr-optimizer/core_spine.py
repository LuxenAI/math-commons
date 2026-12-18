"""Mandatory words and sharp avoidance prices at lead one. See CORE_SPINE.md."""
from collections import defaultdict, deque
from heapq import heappop, heappush
from itertools import groupby
from pathlib import Path

from core_bits import Edges
from core_floor import FIRST, MARK, copyable, js
from emit import render, stream
from joint_floor import whole
from optimize import HEADER, capacity

START = (0,b'','±')
END = (0,b'','')
BEFORE = (0,b'','∥')
AFTER = (0,b'','‖')
OUT = Path(__file__).resolve().parent/'out'/'core-spine'


def reachable(graph, start):
    seen = set()
    todo = [start]
    while todo:
        u = todo.pop()
        if u not in seen:
            seen.add(u)
            todo.extend(v for v,_,_ in graph.get(u,()))
    return seen


def live_graph(edges):
    """Keep every change that can occur on a successful single-lead core."""
    g = edges.graph
    graph = {}
    parents = defaultdict(set)
    todo = deque([START])
    while todo:
        u = todo.popleft()
        if u in graph:
            continue
        a,p,q = u
        arcs = set()
        for c,e,m,w,t,r in g.choices(a,p,q):
            if len(t)>1 or sum(map(g.inactive,t))!=int(e==20 and bool(r)):
                continue
            v = e if r else 0,r,t
            arcs.add((v,(c,e,m,w),not copyable(c,w)))
            parents[v].add(u)
            if v!=END:
                todo.append(v)
        graph[u] = tuple(sorted(arcs))
    live = {END}
    todo.append(END)
    while todo:
        for v in parents[todo.popleft()]:
            if v not in live:
                live.add(v)
                todo.append(v)
    active = {u:tuple(arc for arc in row if arc[0] in live)
              for u,row in graph.items() if u in live}
    sizes = len(graph),len(active),sum(map(len,active.values()))
    assert sizes==(2199,493,710)
    print('Reachable nonterminal states, live nonterminal states, live arcs',sizes)
    bad = set()
    for u,row in active.items():
        for v,label,marked in row:
            c,e,m,w = label
            assert m in (4,8,13)
            if marked:
                bad.add((u,v,label))
            if v==BEFORE or u==AFTER:
                assert e!=20
    assert bad=={(BEFORE,AFTER,('∥',20,m,b'\x81a')) for m in (4,8)}
    assert BEFORE not in reachable(active,AFTER)
    for c in '∥‖':
        assert all(e!=20 for _,e,m,w in edges.copies[c])
    print('Only uncopyable changes', sorted(arc[2] for arc in bad))
    return active


def token(label):
    return label[0],label[3]


def charge(e,m,label,kind):
    _,a,b,w = label
    if kind==0:
        return 1
    if kind==1:
        return len(w)
    body = 8*len(w) if b==4 else 13
    return body+12*(e!=a)+HEADER[b][kind-2]*((a,b)!=(e,m))


def avoiding(graph,tests,kind,project=token):
    """Minimize among successful marked paths containing none of the tests."""
    assert all(t and t[0]==project(FIRST) and len(t)>1 for t in tests)
    root = START,False,(1,)*len(tests),FIRST[1],FIRST[2]
    dist = {root:charge(0,0,FIRST,kind)}
    todo = [(dist[root],root)]
    prev = {root:None}
    while todo:
        d,s = heappop(todo)
        if d!=dist[s]:
            continue
        u,hit,matched,e,m = s
        if u==END and hit:
            path = []
            while prev[s]:
                s,label = prev[s]
                path.append(label)
            return d,(FIRST,*reversed(path))
        for v,label,flag in graph.get(u,()):
            symbol = project(label)
            progress = tuple(k+int(t[k]==symbol) for k,t in zip(matched,tests))
            if any(k==len(t) for k,t in zip(progress,tests)):
                continue
            nxt = v,hit or flag,progress,label[1],label[2]
            cost = d+charge(e,m,label,kind)
            if cost<dist.get(nxt,10**9):
                dist[nxt] = cost
                prev[nxt] = s,label
                heappush(todo,(cost,nxt))
    return None,()


def replay(graph,path,expected):
    u = START
    hits = 0
    assert path[0]==FIRST
    for label in path[1:]:
        (u,hit), = [(v,h) for v,z,h in graph[u] if z==label]
        hits += int(hit)
    assert u==END and hits==1
    text = ''.join(c for c,_,_,_ in path)
    raw = b''.join(w for _,_,_,w in path)
    groups = groupby(path,key=lambda z:z[1:3])
    segs = [(e,m,b''.join(z[3] for z in row)) for (e,m),row in groups]
    assert ''.join(t for _,t in js([(m,e,w) for e,m,w in segs]))==text
    assert ''.join(whole(e,b''.join(w for _,_,w in row))
                   for e,row in groupby(segs,key=lambda z:z[0]))==text
    bits = tuple(len(stream(v,segs)) for v in (1,10,27))
    assert (len(text),len(raw),*bits)==expected
    version = next(v for v in range(1,41)
                   if bits[int(v>=10)+int(v>=27)]<=capacity(v,'L'))
    stem = str(len(text))
    (OUT/(stem+'.txt')).write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/(stem+'-words.txt')).write_text(
        ''.join(f'{c} {e} {m} {w.hex()}\n' for c,e,m,w in path),encoding='utf8')
    for v in (version,27):
        png = render(text,raw,'L',v,segs)
        (OUT/f'{stem}-{v}-L.png').write_bytes(png)
    print('Scalars, bytes, bits, rendered L versions',len(text),len(raw),bits,version,27)


def omit(row,indices):
    return tuple(t for i,t in enumerate(row) if i not in indices)


def check():
    graph = live_graph(Edges())
    OUT.mkdir(parents=True,exist_ok=True)
    canonical = avoiding(graph,(),4)[1]
    assert canonical[8]==MARK
    full = tuple(map(token,canonical))
    assert len(full)==len(set(full))==49
    left = {11}
    right = {30,31,32,33}
    assert [full[i] for i in sorted(left|right)]==[
        ('∩',b'\x81\xbf'),('鞅',b'\xf7\xb1'),('貪',b'\xe6\xc3'),
        ('宴',b'\xd1\xe7'),('ﾑ',b'\xd1')]
    size48 = omit(full,left)
    size45 = omit(full,right)
    size44 = omit(full,left|right)
    chars = tuple(c for c,w in full)
    assert len(set(chars))==49
    size46 = omit(chars,{31,32,33})
    assert avoiding(graph,(size44,),0)==(None,())
    assert avoiding(graph,(size46,),0,lambda z:z[0])==(None,())
    print('Mandatory word pairs',len(size44),'mandatory text scalars',len(size46))
    baseline = (49,94,1517,1617,1685)
    skip4 = (67,130,2135,2267,2367)
    skip1 = (76,146,2450,2610,2722)
    skip5 = (94,182,3068,3260,3404)
    assert tuple(a+b-c for a,b,c in zip(skip1,skip4,baseline))==skip5
    for tests,answer,absent in [
        ((),baseline,set()), ((size48,),skip4,right),
        ((size45,),skip1,left), ((size48,size45),skip5,left|right)]:
        results = [avoiding(graph,tests,k) for k in range(5)]
        assert tuple(v for v,_ in results)==answer
        path = results[-1][1]
        assert set(full)-set(map(token,path))=={full[i] for i in absent}
        if answer==skip4:
            assert set(chars)-{z[0] for z in path}==set(chars[31:34])
        replay(graph,path,answer)
    assert tuple(avoiding(graph,(full,),k)[0] for k in range(5))==skip4
    print('First possible loss from full ordered sequence',skip4)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
