"""Price arbitrary walks on the short-shift queue graph by aligned cost modulo 540."""
from collections import defaultdict, deque
from csv import writer
from heapq import heappop, heappush
from itertools import groupby
from pathlib import Path

from emit import render, stream
from hanzi_bound import version
from native_dot import advance, pieces
from native_exact import shortest
from native_limit import pages, table
from native_pair import cells
from native_peak import route_peak
from native_short import MASK, OPENER, graph, meet, rings, start, step
from optimize import band_of, capacity

OUT = Path(__file__).resolve().parent/'out'/'native-residue'
# Each width band gives a, b for bY - aX, truncation threshold,
# whole-shift floor, avoiding floor (100Y - 43X), and floor via pivot.
BANDS = {1:(2,5,7530,7263,136983,7287), 2:(11,27,42500,41360,147330,41628)}
# Old version, level, demand an exact one-bit overflow, new version, prices.
RENDER = {
    (40,'L',False):(26,22505,10477),
    (40,'L',True):(26,22497,10497),
    (37,'L',False):(24,19500,9260),
    (38,'M',False):(25,15939,7841),
    (28,'H',False):(22,5051,3489),
}
INF = 10**10
MOD = 540


def transitions(local,short=None,*,states=None):
    if states is None:
        allowed = set(graph(local,short)[0])|rings().keys()
        assert len(allowed)==3450
    else:
        allowed = states
    chars = {(m,w):chr(c) for p,c,r,t,e,m,w in local if c}
    rules = defaultdict(list)
    for p,c,r,t,e,m,w in local:
        rules[p,c].append((r,t,(e,m,pages(m,w)),(chars[m,w],e,m,w)))
    raw = {}
    for u in allowed:
        tail = (u&MASK)>>16
        moves = []
        for r,t,label,cell in rules[u>>48,u&65535]:
            q = tail | (t<<(16*((tail.bit_length()+15)//16)))
            v = (r<<48)|q
            if q<=MASK and v in allowed:
                moves.append((v,label,cell))
        raw[u] = sorted(moves)
    if states is None:
        assert sum(map(len,raw.values()))==9099
    print('Queues including all rotations' if states is None else 'Queues after cuts',
          len(allowed),'edges',sum(map(len,raw.values())))
    return raw


def build(raw,band,counts):
    row,last,x0,y0 = start(2,band)
    assert (x0,y0)==(45,41+2*band)
    nodes = [(OPENER,row,last)]
    ids = {nodes[0]:0}
    net = []
    ends = []
    for u,row,last in nodes:
        adj = []
        if u:
            for v,label,cell in raw[u]:
                r,k,x,y = step(2,band,row,last,label)
                key = v,r,k
                if key not in ids:
                    ids[key] = len(nodes)
                    nodes.append(key)
                adj.append((ids[key],x,y,cell))
        else:
            ends.append(len(net))
        net.append(adj)
    assert len(ends)==1 and not net[ends[0]]
    pivot = ids[(ord('·')+(ord('←')<<16),(((29,13,0),0),),(30,13,0))]
    i = pivot
    x = y = 0
    for cell in pieces()[1]:
        (i,dx,dy,_), = [z for z in net[i] if z[3]==cell]
        x += dx
        y += dy
    assert i==pivot and (x,y)==(MOD,212+4*band)
    assert (len(nodes),sum(map(len,net)))==counts
    print('Band',band,'priced states',len(nodes),
          'edges',sum(map(len,net)))
    return net,ends[0],pivot


def potentials(net,end,a,b,skip=None):
    rev = [[] for _ in net]
    for u,adj in enumerate(net):
        for v,x,y,_ in adj:
            if skip not in (u,v):
                rev[v].append((u,b*y-a*x))
    h = [INF]*len(net)
    h[end] = 0
    todo = deque([end])
    pending = {end}
    while todo:
        v = todo.popleft()
        pending.remove(v)
        for u,cost in rev[v]:
            if h[u]>h[v]+cost:
                h[u] = h[v]+cost
                if u not in pending:
                    todo.append(u)
                    pending.add(u)
    assert h[end]==0
    for v in range(len(net)):
        if h[v]!=INF:
            for u,cost in rev[v]:
                assert h[u]!=INF and h[u]<=cost+h[v]
    return h


def residues(raw,band,counts):
    net,end,pivot = build(raw,band,counts)
    a,b,cap,base,barrier,via = BANDS[band]
    h = potentials(net,end,a,b)
    x0,y0 = start(2,band)[2:]
    assert max(h)<INF and h[0]+b*y0-a*x0==base
    avoid = potentials(net,end,43,100,pivot)
    assert avoid[0]+100*y0-43*x0==barrier
    root = 0,False,x0
    dist = {root:base}
    work = [(base,root)]
    prev = {}
    while work:
        value,key = heappop(work)
        if dist[key]!=value:
            continue
        u,hit,r = key
        for v,x,y,cell in net[u]:
            nxt = v,hit or v==pivot,(r+x)%MOD
            w = value+b*y-a*x+h[v]-h[u]
            if w<dist.get(nxt,cap):
                dist[nxt] = w
                prev[nxt] = key,x,cell
                heappush(work,(w,nxt))
    for (u,hit,r),value in dist.items():
        for v,x,y,_ in net[u]:
            nxt = v,hit or v==pivot,(r+x)%MOD
            assert dist.get(nxt,cap)<=value+b*y-a*x+h[v]-h[u]
    costs = [dist.get((end,True,r),cap) for r in range(MOD)]
    assert min(costs)==via
    print('Reduced search',len(dist),'labels,',sum(v<cap for v in costs),
          'residues below',cap,'minimum',min(costs))
    return costs,prev,pivot,end


def lower(costs,band,x,exact,want):
    a,b,cap,base,barrier,via = BANDS[band]
    delta = 2*(2-band)
    # A putative improvement needs exactly one shift through the pivot.
    assert 100*(want-1)-43*x<barrier
    limit = b*(want-1)-a*x
    one = (b-a)*41-b*delta
    assert 41*limit<one*x
    assert limit<min(cap,2*base,via+2*one)
    # Outside the shift at most one aligned segment can help.
    options = [(0,0)]
    if limit>=via+one:
        assert via+(b-a)*80-b*delta>limit
        for t in (41,45,54,58,67,71):
            for merge in ((0,32) if exact else (0,)):
                options.append((t,merge))
    for t,merge in options:
        start = x+merge-t
        for r,c in enumerate(costs):
            d = (r-start)%MOD
            if exact and d:
                continue
            assert b*(want-1)<a*(start+d)+c+b*(t-delta*int(t>0))


def recover(prev,pivot,end,x):
    route = []
    key = end,True,x%MOD
    spent = 45
    while key!=(0,False,45):
        key,dx,cell = prev[key]
        spent += dx
        route.append((key[0],cell))
    n,rem = divmod(x-spent,MOD)
    assert n>=0 and not rem
    head,loop,_ = pieces()
    rows = [head[0]]
    for u,cell in reversed(route):
        if u==pivot and n:
            rows.extend(loop*n)
            n = 0
        rows.append(cell)
    assert not n
    return rows


def verify(level,v,u,x,y,rows,exact,rendered,folder):
    assert x>=capacity(v-1,level)+1
    assert not exact or x==capacity(v-1,level)+1
    assert advance(rows)==('',3)
    group = groupby(rows,key=lambda row:row[1:3])
    route = [(e,m,b''.join(r[-1] for r in run)) for (e,m),run in group]
    assert len(stream(u,route))==y
    text = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    tag = f'{level}-{v}'+('-one' if exact else '')
    seq = list(cells(text,raw))
    assert seq==[(m,c,w) for c,e,m,w in rows]
    visible = (v,level,exact) in rendered
    if visible:
        assert rendered[v,level,exact]==(u,x,y)
        (folder/f'{tag}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    for flag,k,bits,label in ((True,v,x,'aligned'),(False,u,y,'best')):
        plans = [shortest(text,seq,i,aligned=flag) for i in range(3)]
        costs = tuple(z.bits for z in plans)
        assert version(costs,level)==k
        plan = plans[band_of(k)]
        assert len(stream(k,plan.segments))==plan.bits==bits
        peak = route_peak(text,raw,plan)
        assert peak==(0 if flag else 3)
        if visible:
            file = folder/f'{tag}-{label}.png'
            file.write_bytes(render(text,raw,level,k,plan.segments))
            file.with_suffix('.segments').write_text(
                ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments),encoding='ascii')
            print(tag,len(text),'cells',label,costs,'peak',peak,f'{k}-{level} verified')


def cases():
    for level in 'LMQH':
        for v in range(28,41):
            yield level,v,False
    yield 'L',40,True


def check():
    local = list(table())
    raw = transitions(local,meet(local))
    thresholds(raw,RENDER,OUT,(9287,25302))


def thresholds(raw,rendered,folder,graph_counts,cutoffs=None):
    labels = {b:residues(raw,b,graph_counts) for b in BANDS}
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/'prices.csv').open('w',encoding='ascii',newline='') as file:
        out = writer(file,lineterminator='\n')
        out.writerow(('level','aligned','one_bit_required','cells','X','best','Y'))
        counts = {1:0,2:0}
        for level,v,exact in cases():
            x0 = capacity(v-1,level)+1
            assert 13*((x0+44)//45)>capacity(9,level)
            for band in BANDS:
                a,b = BANDS[band][:2]
                costs,prev,pivot,end = labels[band]
                y,x = min(((c+a*z+b-1)//b,z) for r,c in enumerate(costs)
                          if not exact or r==x0%MOD
                          for z in [x0+(r-x0)%MOD])
                top = 26 if band==1 else 40
                want = min(y,capacity(top,level)+1)
                if cutoffs is not None:
                    assert b*(want-1)-a*x0<cutoffs[band]
                lower(costs,band,x0,exact,want)
                if y<=capacity(top,level):
                    break
            else:
                raise AssertionError('No destination')
            u = next(k for k in range(10,41) if capacity(k,level)>=y)
            assert band_of(u)==band and u<v
            rows = recover(prev,pivot,end,x)
            verify(level,v,u,x,y,rows,exact,rendered,folder)
            out.writerow((level,v,int(exact),len(rows),x,u,y))
            counts[band] += 1
    assert counts=={1:46,2:7}
    print('Sharp thresholds 52 and one exact overflow, by destination band',counts)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
