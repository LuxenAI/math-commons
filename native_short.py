"""Exact savings on short native shifts and bounds with repeatable Hanzi loops."""
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from emit import render, stream
from hanzi_bound import fraction, version
from native_dot import advance, pieces
from native_exact import shortest
from native_limit import baseline, charge, pages, table
from native_pair import cells
from native_peak import route_peak
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-short'
# Level, short input length, aligned version, shifted version, X and Y.
FIRST = [
    ('L',82,12,11,2596,2574), ('M',84,14,13,2708,2596),
    ('Q',83,17,16,2639,2565), ('H',84,19,18,2506,2504),
]
# Level, copies of the 12-cell loop, versions, X and Y.
LONG = [
    ('L',35,39,25,21632,10124), ('M',25,38,25,15992,7890),
    ('Q',16,38,26,11409,6029), ('H',12,39,28,9152,5284),
]
OPENER = ord('±')
MASK = (1<<48)-1
MAX = 85


def sample(level,count,repeat):
    if not repeat:
        text,h = (ROOT/f'native_short_{level}.txt').read_text(encoding='utf8').splitlines()
        assert len(text)==count
        return text,bytes.fromhex(h)
    head,loop,_ = pieces()
    tail = []
    for line in (ROOT/f'native_tail_{level}.txt').read_text(encoding='utf8').splitlines():
        c,e,m,h = line.split()
        tail.append((c,int(e),int(m),bytes.fromhex(h)))
    assert len(head)+len(tail)<=MAX
    assert advance(head)==('·←',2) and advance(tail,'·←')==('',3)
    tape = head+loop*count+tail
    assert advance(tape)==('',3)
    runs = groupby(tape,key=lambda z:z[1:3])
    labels = [(e,m,b''.join(row[3] for row in seq)) for (e,m),seq in runs]
    _,repetitions,_,u,_,y = next(z for z in LONG if z[0]==level)
    assert len(stream(u,labels))==y+(count-repetitions)*(216 if u<27 else 220)
    return ''.join(c for c,e,m,w in tape),b''.join(w for c,e,m,w in tape)


def samples():
    for repeat,items in ((False,FIRST),(True,LONG)):
        for e,n,v,u,x,y in items:
            yield e+('-loop' if repeat else '-first'),e,v,u,x,y,*sample(e,n,repeat)


def images():
    OUT.mkdir(exist_ok=True,parents=True)
    for tag,e,v,u,x,y,t,r in samples():
        seq = list(cells(t,r))
        (OUT/f'{tag}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for name,k,price,lead in [('aligned',v,x,0),('best',u,y,3)]:
            plans = [shortest(t,seq,b,aligned=lead==0) for b in range(3)]
            assert version([p.bits for p in plans],e)==k
            p = plans[band_of(k)]
            assert p.bits==price and route_peak(t,r,p)==lead,(tag,p.bits,price)
            assert len(stream(k,p.segments))==price
            png = render(t,r,e,k,p.segments)
            (OUT/f'{tag}-{name}.png').write_bytes(png)
            (OUT/f'{tag}-{name}.segments').write_text(''.join(
                f'{a} {m} {w.hex()}\n' for a,m,w in p.segments),encoding='ascii')
        print(tag,len(t),'cells',v,'to',u,'bits',x,'to',y)


def meet(local):
    raw = ''.join(f'{p} {c} {r} {t}\n' for p,c,r,t,*_ in local)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'meet'
        run(['g++','-O3','-std=c++17',ROOT/'native_short.cpp','-o',exe],check=True)
        return check_output([exe],text=True,input=raw)


def graph(local,data):
    first,*lines = data.splitlines()
    assert first=='16120955 15379400 547'
    dist = {u:(a,b) for u,a,b in (map(int,l.split()) for l in lines)}
    assert dist[OPENER]==(0,66) and dist[0]==(66,0) and len(dist)==3445
    rules = defaultdict(list)
    for p,c,r,t,e,m,w in local:
        assert c or w!=bytes.fromhex('a1a4')
        rules[p,c].append((r,t,(e,m,pages(m,w))))
    edges = defaultdict(list)
    for u in dist:
        tail = (u&MASK)>>16
        for r,t,label in rules[u>>48,u&65535]:
            q = tail | (t << (16*((tail.bit_length()+15)//16)))
            v = (r<<48) | q
            if q<=MASK and v in dist:
                edges[u].append((v,label))
    total = sum(map(len,edges.values()))
    assert total==9087 and not edges[0]
    print('Forward, reverse, meetings',first,'viable',len(dist),'arcs',total)
    return dist,edges


def rings():
    # One traversal of any rotation returns to the same two-character queue.
    # Subsequent copies have zero weighted cost for the indicated slope.
    loop = pieces()[1]
    result = {}
    for j in range(12):
        rows = loop[j:]+loop[:j]
        q = rows[0][0]+rows[1][0]
        assert advance(rows,q)==(q,2)
        result[ord(q[0])+(ord(q[1])<<16)] = [(e,m,pages(m,w)) for c,e,m,w in rows]
    return result


def step(i,j,row,last,label):
    e,m,choices = label
    x,nr = baseline(i,row,m,choices)
    y,nl = charge(j,last,e,m)
    return nr,nl,13+x,13+y


def start(i,j):
    empty = (0,0,0)
    return step(i,j,((empty,0),),empty,(15,13,pages(13,bytes.fromhex('a1b1'))))


def short(dist,edges,b):
    row,last,x,y = start(b,b)
    # Retain the minimum shifted price for each aligned total at middle widths.
    # Else only the gain matters, so the first coordinate stays zero.
    now = {(OPENER,row,last,False,x if b==1 else 0):y if b==1 else y-x}
    gains = {}
    for n in range(2,MAX+1):
        nxt = {}
        for (u,row,last,dot,X),Y in now.items():
            for v,label in edges[u]:
                if n+dist[v][1]>MAX:
                    continue
                nr,nl,dx,dy = step(b,b,row,last,label)
                key = v,nr,nl,dot or (u&65535)==ord('·'),X+(dx if b==1 else 0)
                val = Y+dy-(0 if b==1 else dx)
                if val<nxt.get(key,10**9):
                    nxt[key] = val
        now = nxt
        for (v,_,_,dot,X),Y in now.items():
            if v:
                continue
            bucket = gains.setdefault((n,dot),{})
            bucket[X] = min(Y,bucket.get(X,10**9))
    return gains


def onset(dist,edges):
    for b in range(3):
        result = short(dist,edges,b)
        peak = {k:max(x-y for x,y in pairs.items()) for k,pairs in result.items()}
        assert min(n for (n,dot),s in peak.items() if s>0)==82
        assert min(n for (n,dot),s in peak.items() if not dot and s>0)==85
        assert min(n for n,dot in peak if dot)==79
        assert max(s for (n,_),s in peak.items() if n<82)==(-22,-8,-12)[b]
        assert tuple(peak[n,True] for n in (82,83,84,85))==(
            (6,53,89,116),(22,74,112,142),(20,76,116,148))[b]
        for n in range(67,MAX+1):
            print('Band',b,'cells',n,'best gain without and with dot',
                  peak[n,False],peak.get((n,True),'-'))
        if b!=1:
            continue
        for e,length,*_ in FIRST:
            # All other possible cells on a shorter improving input
            # are aligned, charged separately at <=43 bits per cell.
            hits = set()
            for (n,dot),pairs in result.items():
                if n>length:
                    continue
                for x,y in pairs.items():
                    if y>=x:
                        continue
                    for count in range(n,length+1):
                        for v in range(10,27):
                            if y<=capacity(v,e)<x+43*(count-n):
                                hits.add(count)
            assert hits=={length},(e,hits)
            print(e,'earliest possible version saving',length)


def price_floor(dist,edges,i,j,a,b):
    # Minimize bY-aX. Allow a free choice to insert one or more full
    # rotations at any compatible queue, charging only the first pass.
    cycles = rings()
    row,last,x,y = start(i,j)
    now = {(OPENER,row,last):b*y-a*x}
    low = 10**9
    for n in range(2,MAX+1):
        if a:
            for (u,row,last),cost in list(now.items()):
                if u not in cycles:
                    continue
                for repeat in range(2):
                    old = row,last,cost
                    for label in cycles[u]:
                        row,last,dx,dy = step(i,j,row,last,label)
                        cost += b*dy-a*dx
                    if repeat:
                        assert (row,last,cost)==old
                here = u,row,last
                now[here] = min(cost,now.get(here,10**9))
        nxt = {}
        for (u,row,last),cost in now.items():
            for v,label in edges[u]:
                if n+dist[v][1]>MAX:
                    continue
                nr,nl,dx,dy = step(i,j,row,last,label)
                value = cost+b*dy-a*dx
                if not v:
                    low = min(low,value)
                elif value<nxt.get((v,nr,nl),10**9):
                    nxt[v,nr,nl] = value
        now = nxt
    return low


def ceilings(dist,edges):
    y0 = price_floor(dist,edges,0,0,0,1)
    print('Narrow minimum before loop insertions',y0)
    assert y0==2103 and y0>capacity(9,'L')
    rules = {}
    for i,j,a,b in [(2,2,11,27),(2,1,2,5),(1,1,18,43)]:
        c = price_floor(dist,edges,i,j,a,b)
        rules[i,j] = a,b,c
        print('Bands',i,j,b,'Y -',a,'X >=',c)
    assert rules=={(2,2):(11,27,41360),(2,1):(2,5,7263),(1,1):(18,43,62129)}
    for e,_,v0,u0,_,_ in LONG:
        possible = []
        for u in range(10,40):
            for v in range(u+1,41):
                a,b,c = rules[band_of(v-1),band_of(u)]
                if b*capacity(u,e)-a*(capacity(v-1,e)+1)>=c:
                    possible.append((fraction(v,u),v,u))
        area,v,u = min(possible)
        gap = max(v-u for _,v,u in possible)
        print(e,'best possible remaining area',area,v,u,'drop at most',gap)
        assert area==fraction(v0,u0) and gap==v0-u0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    images()
    local = list(table())
    dist,edges = graph(local,meet(local))
    onset(dist,edges)
    ceilings(dist,edges)
