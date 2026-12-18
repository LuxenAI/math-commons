"""Unrestricted run floors and exact minima at completed lead up to two."""
from collections import deque
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from emit import render, stream
from native_carry import trim
from native_dot import advance
from native_limit import graph, table
from optimize import capacity

ROOT = Path(__file__).resolve().parent
LEFT,RIGHT = 16,14
DECLARATIONS = LEFT+RIGHT+1
SEGMENTS = DECLARATIONS+1


def ending(rows):
    # An empty queue can only result from a rule emitting nothing.
    # The last two rules consume no queued scalar, so both predecessors
    # must also have empty queues.
    def possible(r):
        return [(p,c,e,m) for p,c,t,x,y,e,m in rows if t==r and not x and not y]
    assert possible(0)==[(32,0,26,13)]
    assert possible(32)==[(154,0,26,8)]
    print('Forced final mode change on page 26, at least',SEGMENTS,'segments')


def declarations():
    rows = trim([(p,c,r,t&65535,t>>16,e,m) for p,c,r,t,e,m,w in table()])
    assert len(rows)==128960
    data = ''.join(' '.join(map(str,row))+'\n' for row in rows)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'runs'
        run(['g++','-std=c++17','-O3',ROOT/'native_run_floor.cpp','-o',exe],check=True)
        run([exe,str(LEFT),str(RIGHT),'0'],input=data,text=True,check=True)
    ending(rows)


def restricted(edges,letters,segments):
    # Last assignment and native mode suffice. Among equal run counts,
    # break ties by length so that backtracking strictly decreases cost.
    root = -1,0,0
    dist = {root:(0,0)}
    prev = {}
    todo = deque([root])

    def moves(key):
        u,k,l = key
        d,n = dist[key]
        for v,e,m,w in edges[u]:
            change = k!=e or (segments and l!=m)
            yield (v,e,m),(d+change,n+1),w

    while todo:
        key = todo.popleft()
        for nxt,cost,w in moves(key):
            if nxt not in dist or cost<dist[nxt]:
                dist[nxt] = cost
                prev[nxt] = key,w
                todo.append(nxt)
    assert len(dist)==131090
    for key in dist:
        assert all(dist[t]<=cost for t,cost,_ in moves(key))
    cost,key = min((cost,k) for k,cost in dist.items() if not k[0])
    assert cost==((48,68) if segments else (43,67))
    path = []
    while key!=root:
        _,e,m = key
        key,w = prev[key]
        path.append((letters[m,w],e,m,w))
    path.reverse()
    assert advance(path)==('',2)
    text = ''.join(c for c,_,_,_ in path)
    raw = b''.join(w for _,_,_,w in path)
    plan = [(e,m,b''.join(z[3] for z in rows))
            for (e,m),rows in groupby(path,key=lambda row:row[1:3])]
    eci = sum(1 for _ in groupby(plan,key=lambda z:z[0]))
    assert (len(plan) if segments else eci)==cost[0] and len(text)==cost[1]
    v = next(i for i in range(10,27) if len(stream(i,plan))<=capacity(i,'M'))
    render(text,raw,'M',v,plan)
    print('Peak two minimum', 'segments' if segments else 'ECI', *cost,
          'verified at',v,'M',len(stream(v,plan)),'bits')
    print(text)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    declarations()
    edges = graph()
    letters = {(m,w):chr(c) for p,c,r,t,e,m,w in table() if c}
    for segments in (False,True):
        restricted(edges,letters,segments)


if __name__=='__main__':
    verify()
