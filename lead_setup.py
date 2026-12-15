"""Shortest monotone lead setup by circular interval refinement."""
from collections import defaultdict, deque
from functools import cache
from heapq import heappush, heappop
from itertools import count, groupby
import json
from pathlib import Path
from subprocess import check_output

from joint_floor import whole
from mappings import clean
from native_ratio import alphabet, price
from optimize import HEADER
from projection import SET


def catalogue():
    words = alphabet()
    # Only the multibyte assignments can map two bytes to a single
    # JavaScript scalar. The other decoders consume one byte at a time.
    req = [(4,e,bytes([i]).hex()) for i in range(128,256) for e in sorted(SET)]
    for i in range(0x8000,0x10000):
        x = i.to_bytes(2,'big')
        if 0x81<=x[0]<=0x9f or 0xe0<=x[0]<=0xeb:
            req.append((8,0,x.hex()))
        if 0xa1<=x[0]<=0xfa:
            req.append((13,0,x.hex()))
        req.extend((4,e,x.hex()) for e in (20,26,28,29))
    driver = Path(__file__).with_name('joint_floor.js')
    def decode():
        for start in range(0,len(req),50000):
            arg = json.dumps(req[start:start+50000]).encode()
            labels,results = json.loads(check_output(['node',str(driver)],input=arg))
            assert set(labels)==SET|{0,1,170}
            yield from results
    rows = defaultdict(set)
    for (m,a,h),c in zip(req,decode(),strict=True):
        x = bytes.fromhex(h)
        if not c or len(c)!=1 or c.isascii() or not clean(c) or c in ('\ufffd','\ufeff'):
            continue
        for e in ([a] if a else sorted(SET)):
            d = whole(e,x)
            if d and all(clean(z) and z not in ('\ufffd','\ufeff') for z in d):
                assert len(d)<=2
                rows[c].add((d,e,m,x))
    for x,cs in words.items():
        if len(x)==3:
            c, = cs
            assert x==c.encode()
            rows[c].add((c,26,4,x))
    broad = {c:sorted(choices) for c,choices in sorted(rows.items())}
    narrow = {c:[v for v in choices if c in words[v[-1]]] for c,choices in broad.items()}
    return narrow,broad


def index(rows):
    back = defaultdict(set)
    forks = defaultdict(set)
    heads = []
    for c,choices in rows.items():
        for d,e,m,x in choices:
            if len(d)==1:
                back[d].add(c)
            else:
                forks[d[0]].add((c,d[1]))
                if d[0]==c:
                    heads.append((c,d[1],e,m,x))
    @cache
    def roots(goal):
        possible = set(goal) if len(goal)==1 else set()
        for i in range(1,len(goal)):
            a,b = roots(goal[:i]),roots(goal[i:])
            for u in a:
                possible.update(c for c,v in forks[u] if v in b)
        queue = deque(possible)
        while queue:
            for c in back[queue.popleft()]:
                if c not in possible:
                    queue.append(c)
                    possible.add(c)
        return possible

    @cache
    def actions(c,goal):
        choices = []
        for d,e,m,x in rows.get(c,()):
            if len(d)==1:
                if d in roots(goal):
                    choices.append((((d,goal),),e,m,x))
            else:
                for i in range(1,len(goal)):
                    u,v = goal[:i],goal[i:]
                    if d[0] in roots(u) and d[1] in roots(v):
                        choices.append((((d[0],u),(d[1],v)),e,m,x))
        return choices

    print('Labels',sum(map(len,rows.values())),'seeds',heads,flush=True)
    return heads,roots,actions


def search(graph,goal,band):
    heads,roots,actions = graph
    dist = {}
    trace = {}
    queue = []
    serial = count()
    def push(row,e,m,x,last,c,previous=None):
        token = c,e,m,x
        if band is None:
            cost = 1
            e=m=0
        else:
            cost = price(m,len(x))+HEADER[m][band]*((e,m)!=last)+12*(e!=last[0])
        if previous is not None:
            cost+=dist[previous]
        key = row,e,m
        if cost<dist.get(key,10**9):
            dist[key] = cost
            trace[key] = (previous,token)
            heappush(queue,(cost,next(serial),key))

    for i in range(len(goal)):
        t = goal[i:]+goal[:i]
        for c,d,e,m,x in heads:
            if d in roots(t):
                for first in (21,23,24):
                    push(((d,t),),e,m,x,(first,4),c)
    expanded = 0
    while queue:
        value,_,key = heappop(queue)
        if dist[key]!=value:
            continue
        row,e,m = key
        if len(row)==len(goal) and ''.join(a for a,_ in row)==goal:
            out = []
            while key is not None:
                key,token = trace[key]
                out.append(token)
            print(goal,band,value,'length',len(out),'expanded',expanded,flush=True)
            return value,out[::-1]
        expanded+=1
        c,g = row[0]
        for children,a,b,x in actions(c,g):
            push(row[1:]+children,a,b,x,(e,m),c,key)
    print(goal,band,'unreachable',expanded,flush=True)


def check_path(target,steps,band,value):
    """Verify grouped reader output and price, including the initial euro."""
    from emit import stream
    plan = [('€',23,4,b'\x80')]+steps
    segments = [(e,m,b''.join(x for _,_,_,x in g))
                for (e,m),g in groupby(plan,lambda v:v[1:3])]
    t = ''.join(v[0] for v in plan)
    cpp = ''.join(whole(e,b''.join(x for _,_,x in g))
                  for e,g in groupby(segments,lambda v:v[0]))
    assert cpp==t+target
    driver = Path(__file__).with_name('joint_floor.js')
    req = [(m,e if m==4 else 0,x.hex()) for e,m,x in segments]
    _,js = json.loads(check_output(['node',str(driver)],input=json.dumps(req).encode()))
    assert ''.join(js)==t
    if band is None:
        assert len(steps)==value
    else:
        assert len(stream((1,10,27)[band],segments))==value+20+HEADER[4][band]
    return t,b''.join(v[3] for v in plan)


def verify():
    narrow,broad = catalogue()
    for rows,lengths in ((narrow,(32,92)),(broad,(30,88))):
        graph = index(rows)
        for goal,n,prices in zip(('·⊥','·⊥·⊥'),lengths,
                                 ((871,912,944),(2294,2422,2502)),strict=True):
            for b,amount in zip((None,0,1,2),(n,*prices),strict=True):
                value,path = search(graph,goal,b)
                assert value==amount
                t,r = check_path(goal,path,b,value)
                if b in (None,1):
                    print('Witness',t,r.hex(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
