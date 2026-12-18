"""26-Q certificate for an interval with packed words and peak lead at most three."""
from collections import Counter, defaultdict, deque
from itertools import product
from pathlib import Path
from subprocess import check_output, run

import multi_lead
from optimize import AN, HEADER


ROOT = Path(__file__).resolve().parent
TMP = ROOT/'.tmp'/'prefix-q-packed'
F, R = 463, 506
PAGES = multi_lead.SET
FIRST = {2:-3,4:8,8:3,13:7}
AGAIN = {2:8,4:0,8:10,13:6}


def charges():
    assert F+R+1==952+12+2*3
    assert HEADER[2][1]+6-24==-3 and HEADER[4][1]==20
    assert [HEADER[m][1]+13-24 for m in (8,13)]==[3,7]
    assert 12+7==19 and 12+3+13+7==35 and 12+7+3+7==29
    labels = list(product(sorted(PAGES),FIRST))
    remembered = labels+[(0,2),(0,4)]

    def credit(u,v):
        return 12*(u[0]!=v[0])+20*(u[1]!=v[1])

    def move(u,v):
        e,m = u
        a,k = v
        again = AGAIN[m] if k==m else 0
        link = 12 if e and e!=a else again
        return FIRST[k]+link+10*((m==4)!=(k==4))+3*(k==2)-3*(m==2)

    def copies(u):
        e,m = u
        yield 8-3*(m==2)+10*(m!=4),(e,4)
        yield 5*(m==2)+10*(m==4),(e,2)
        yield 12-3*(m==2)+10*(m==4),(0,2)

    for u,v in product(remembered,repeat=2):
        c = credit(u,v)
        for w in labels:
            assert 0<=move(u,w)<=c+move(v,w)
        for (a,x),(b,y) in zip(copies(u),copies(v)):
            assert a>=0 and a+credit(x,y)<=c+b
    print('Dominance checks',len(remembered)**2*(len(labels)+3),flush=True)


def capitals(data):
    generated = consumed = 0
    pages = set()
    for p,r,c,s,t,e,m,cost,pad in multi_lead.RECORD.iter_unpack(data):
        incoming = 65<=c<=90
        outgoing = int(65<=s<=90)+int(65<=t<=90)
        assert outgoing<=1
        if incoming:
            assert (e,m)==(25,2)
            consumed += not outgoing
        elif outgoing:
            assert m==8
            pages.add(e)
            generated += 1
    assert pages=={2,7,9,21,22,23,24,26}
    assert (generated,consumed)==(113165,1058)


def recover():
    data = (TMP/'lead-actions.bin').read_bytes()
    capitals(data)
    for p,r,c,s,t,e,m,cost,pad in multi_lead.RECORD.iter_unpack(data):
        assert not s or s>=64 or c==s
        assert not t or t>=64
        if m==2:
            assert not c and not (r or s or t) or c and chr(c) in AN
    binary = TMP/'walk'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         ROOT/'multi_lead.cpp','-o',binary],check=True)
    # 688 + 18 permits both a declaration and two packed end charges.
    assert 310+395+1==688+18
    result = check_output([binary,'310','395','0','packed-q',TMP],text=True)
    print(result,end='',flush=True)
    assert (TMP/'packed-keys.txt').read_bytes()==b''
    print('Unrestricted lead, packed interval S at least 689',flush=True)
    result = check_output([binary,str(F),str(R),'3','packed-q',TMP],text=True)
    print(result,end='',flush=True)
    rows = (TMP/'packed-keys.txt').read_text().splitlines()
    keys = set()
    for row in rows:
        p,*q = map(int,row.split())
        keys.add((p,tuple(q)))
    assert len(keys)==len(rows)==496
    counts = Counter(len(q) for p,q in keys)
    assert counts=={1:51,2:326,3:119}
    print('Recovered keys by lead',sorted(counts.items()))
    return data,keys


def graph(data,keys):
    index = defaultdict(list)
    for p,q in keys:
        index[p,q[0] if q else 0].append(q)
    edges = defaultdict(set)
    for p,r,c,s,t,e,m,cost,pad in multi_lead.RECORD.iter_unpack(data):
        for q in index.get((p,c),()):
            v = r,q[1:]+tuple(x for x in (s,t) if x)
            if v in keys:
                edges[p,q].add((e,m,v,cost))
    copies = (TMP/'lead-copy.bin').read_bytes()
    for p,q in keys:
        if p:
            continue
        v = 0,q[1:]+q[:1]
        if v not in keys:
            continue
        for e in PAGES-{25}:
            if chr(q[0]) in AN:
                assert 65<=q[0]<=90
                edges[p,q].add((e,2,v,5))
            edges[p,q].add((e,4,v,max(8,copies[q[0]])))
    stats = Counter(m for arcs in edges.values() for e,m,v,cost in arcs)
    assert stats=={4:11831,2:2264,13:581,8:535}
    print('Relaxed transitions by mode',sorted(stats.items()))
    return edges


def step(a,e,m,v,cost):
    _,f,k,prior,flag = a
    opening = f!=e or k!=m
    # Pending code 2 requires continuing the second run before leaving it.
    if prior==2 and opening:
        return
    pending = 0
    if opening and e==20 and m in (2,8):
        pending = 2 if prior==1 else 1
    delta = 24*(e!=f)
    if m==4:
        delta += 2*cost+40*opening
    elif m==2:
        delta += -9 if opening else 10
    elif m==8:
        delta += 3 if opening else 26
    else:
        assert m==13
        delta += 11 if opening else 26
    return (v,e,m,pending,flag or m==2),delta


def verify_graph(edges):
    initial = (0,(ord('±'),)),15,13,0,False
    price = {initial:35}
    work,queued = deque([initial]),{initial}

    def moves(a):
        for edge in sorted(edges[a[0]]):
            arc = step(a,*edge)
            if arc is not None:
                yield arc

    while work:
        a = work.popleft()
        queued.remove(a)
        for b,w in moves(a):
            if b not in price or price[b]>price[a]+w:
                price[b] = price[a]+w
                if b not in queued:
                    queued.add(b)
                    work.append(b)
    assert price[initial]==35
    for a,d in price.items():
        assert all(price[b]<=d+w for b,w in moves(a))
    ends = []
    for a,d in price.items():
        (p,q),e,m,pending,flag = a
        if not flag or pending==2 or p or q not in ((ord('豈'),),(ord('姣'),)):
            continue
        for mode in (8 if q==(ord('豈'),) else 13,8,13):
            a,w = step(a,26,mode,(),13)
            d += w
        ends.append(d)
    assert len(price)==19114 and min(ends)==1590
    print('Verified labels',len(price),'packed interval Z lower bound',min(ends))


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    charges()
    TMP.mkdir(exist_ok=True,parents=True)
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous
    verify_graph(graph(*recover()))


if __name__=='__main__':
    verify()
