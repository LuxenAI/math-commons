"""Arbitrary-lead entries to the paired pulse. See PULSE_HEAD.md."""
from collections import defaultdict, deque
from functools import cache
from fractions import Fraction
from itertools import groupby, product
from pathlib import Path
from subprocess import run

from block_floor import catalogue, native
from emit import render, stream
from joint_floor import whole
from lead_setup import index, search, check_path
from mappings import units, HANZI, SHARED
import multi_lead
from optimize import HEADER, offers, solve, certify, capacity, band_of
from cuts import proofs
from five_versions import sample
from projection import js, units as units_from
from transfer_floor import window
from paired import declared, first
from pulse import BODY
from tuned import HEAD, TAIL, ROWS, pieces

GOAL = '·⊥'
COPYABLE = set(HANZI.values())|{SHARED['·']}
SHORT = '”±腽鋺琥剡每藩·×·≠·☆·∵·◆·↑·∥·♂·■·←·∩·℃'
TMP = Path('.tmp')
OUT = Path('out/pulse-head')


def terminal_dominance(band):
    """Extend multi_lead.dominance to the empty terminal and an ending rotation."""
    labels = list(product(multi_lead.SET,(2,4,8,13)))
    special = [(0,0),(0,4)]
    header = {0:0,**{m:h[band] for m,h in HEADER.items()}}

    def change(u,v):
        return 12*(u[0]!=v[0])

    def actual(u,v):
        return change(u,v)+header[v[1]]*(u!=v and not u[1]==v[1]==4)

    def rotation(u):
        return min(header[2],header[4])*(u[1]!=4)

    for u,v in product(labels+special,repeat=2):
        if u[0] and v[0]:
            continue
        credit = change(u,v)+header[v[1]]*(u!=v)
        assert rotation(u)+change(u,v)<=credit+rotation(v)
        assert all(actual(u,w)<=credit+actual(v,w) for w in labels)


def interrupted():
    """Flag a nonempty C++ prefix at any JS word boundary."""
    TMP.mkdir(exist_ok=True)
    multi_lead.basic()
    multi_lead.catalogue()
    multi_lead.audit()
    binary = TMP/'pulse-head'
    run(['g++','-O3','-Wall','-Wextra','-std=c++20','-D_GLIBCXX_ASSERTIONS',
         '-DQR_PULSE_HEAD','multi_lead.cpp','-o',binary],check=True)
    for band,(f,r,lower) in enumerate(((546,560,1067),(580,588,1122),(575,595,1124))):
        multi_lead.dominance(band)
        terminal_dominance(band)
        peak = 12+max(HEADER[m][band]+cost for m,cost in ((2,5),(4,16),(8,13),(13,13)))
        assert lower==f+r+2-peak
        run([binary,str(f),str(r),str(band)],check=True)
        print('Width',band,'with incomplete prefix requires at least',lower,flush=True)
    for unit,f,r,peak,lower in (('scalars',14,22,1,37),('bytes',27,40,2,67)):
        assert lower==f+r+2-peak
        run([binary,str(f),str(r),unit,TMP],check=True)
        print('With incomplete prefix requires at least',lower,unit,flush=True)


def lengths(graph):
    """Project the shortest paths onto the text and the distinct raw words."""
    heads,roots,actions = graph
    edges = defaultdict(list)
    todo = deque([None])
    depth = {None:0}
    for c,b,e,m,x in heads:
        for g in (GOAL,GOAL[::-1]):
            if b in roots(g):
                edges[None].append((((b,g),),c,x))
    while todo:
        v = todo.popleft()
        if v:
            c,g = v[0]
            edges[v] = [(v[1:]+tail,c,x) for tail,_,_,x in actions(c,g)]
        for u,_,_ in edges[v]:
            if u not in depth:
                depth[u] = depth[v]+1
                todo.append(u)
    assert len(depth)==103
    goal, = [v for v in depth if v and ''.join(c for c,_ in v)==GOAL]
    assert depth[goal]==32
    raw = {None:0}
    todo.append(None)
    while todo:
        v = todo.popleft()
        for u,_,x in edges[v]:
            k = raw[v]+len(x)
            if k<raw.get(u,10**9):
                raw[u] = k
                todo.append(u)
    assert raw[goal]==52
    for dist,byte_count in ((depth,False),(raw,True)):
        data = []
        count = 1
        v = goal
        while v is not None:
            previous = defaultdict(set)
            for w,row in edges.items():
                for u,c,x in row:
                    if u==v and dist[w]+(len(x) if byte_count else 1)==dist[v]:
                        previous[w,c].add(x)
            ((v,c),spells), = previous.items()
            if c=='·':
                assert {x.hex() for x in spells}==({'b7'} if byte_count else
                                                       {'b7','a1a4','a150','c2b7'})
            else:
                assert len(spells)==1
            count*=len(spells)
            data.append((c,min(spells,key=len)))
        assert ''.join(c for c,x in reversed(data))==SHORT
        assert count==(1 if byte_count else 4**12)
        print('Bytes' if byte_count else 'Scalars',dist[goal],'distinct pairs',count)
    return SHORT,b''.join(x for c,x in reversed(data))


def prefix_free():
    """Read all complete-to-complete native edges, then restore Byte copies."""
    choices = defaultdict(set)
    for p,r,c,s,t,e,m,n,_ in multi_lead.RECORD.iter_unpack((TMP/'lead-actions.bin').read_bytes()):
        if p or r:
            continue
        assert c and m in (8,13) and n==13 and s
        a = chr(c)
        d = chr(s)+(chr(t) if t else '')
        choices[a].add((d,e,m,dict(native(a))[m]))
    for a in {c for c,_,_ in catalogue()}:
        for e,x in units(a).items():
            choices[a].add((a,e,4,x))
    return {a:sorted(u) for a,u in sorted(choices.items())}


@cache
def copy(prev,c,x):
    """Least aligned copy price, keeping a normalized cost for each final label."""
    costs = {}
    for e,m in offers(c,True).get(x,()):
        if e<=0:
            continue
        assert m in (4,8,13)
        body = 8*len(x) if m==4 else 13
        costs[e,m] = body+min(w+12*(a!=e)+HEADER[m][2]*((a,h)!=(e,m))
                              for a,h,w in prev)
    if not costs:
        return None,0
    k = min(costs.values())
    return tuple(sorted((e,m,w-k) for (e,m),w in costs.items())),k


def products(roots,actions,band):
    """A product of the queue labels, paired final mode and aligned copy DP."""
    s,dx = copy(((0,0,0),),'”',bytes.fromhex('a1b1'))
    todo = deque()
    seen = set()
    for g in (GOAL,GOAL[::-1]):
        if '±' in roots(g):
            v = ((('±',g),),15,13,s)
            yield None,v,41+2*band,dx
            todo.append(v)
            seen.add(v)
    while todo:
        v = todo.popleft()
        q,a,h,prev = v
        c,tag = q[0]
        for tail,e,m,x in actions(c,tag):
            t,dx = copy(prev,c,x)
            if t is None:
                continue
            u = q[1:]+tail,e,m,t
            dy = (8*len(x) if m==4 else 13)+12*(a!=e)+HEADER[m][band]*((a,h)!=(e,m))
            yield v,u,dy,dx
            if u not in seen:
                seen.add(u)
                todo.append(u)


def end(v):
    return v is not None and ''.join(c for c,_ in v[0])==GOAL


def price(graph,band):
    _,roots,actions = graph
    edges = defaultdict(list)
    for v,u,dy,dx in products(roots,actions,band):
        edges[v].append((u,dy,dx))

    # Charges can be negative. Check every resulting difference inequality.
    distances = {None:(0,0,0)}
    todo = deque([None])
    while todo:
        v = todo.popleft()
        d,y,x = distances[v]
        for u,dy,dx in edges[v]:
            value = d+5*dy-2*dx,y+dy,x+dx
            if u not in distances or value<distances[u]:
                distances[u] = value
                todo.append(u)
    for v,row in edges.items():
        for u,dy,dx in row:
            assert distances[u][0]<=distances[v][0]+5*dy-2*dx
    print('Product states',len(distances),'transitions',sum(map(len,edges.values())))
    finishes = [v for v in distances if end(v)]
    best = min(distances[v] for v in finishes)
    assert (len(distances),sum(map(len,edges.values())))==(3037,26008)
    assert best=={1:(1856,912,1352),2:(2016,944,1352)}[band]
    print('Entry comparison width',band)
    print('Minimum 5Y-2X for the entry',best)
    seam = []
    for v in finishes:
        _,a,h,s = v
        _,y,x = distances[v]
        for i,c in enumerate(BODY[0]):
            e,m = (30 if i<11 else 28),13
            s,dx = copy(s,c,BODY[1][2*i:2*i+2])
            x+=dx
            y+=13+12*(a!=e)+HEADER[13][band]*((a,h)!=(e,m))
            a,h = e,m
        seam.append((5*y-2*x,y,x))

    assert min(seam)=={1:(1856,1128,1892),2:(2036,1164,1892)}[band]
    print('Minimum with first period',min(seam))


def tight(bounds,body):
    """A single input attaining both affine constants at the stated widths."""
    t,r = sample(pieces('H'),1)
    assert (len(t),len(r))==(101,203)
    assert js(t,r)['implicit'] is None and (1,3) not in units_from(r[:4])[t[0]]
    assert tuple(z['bits'] for z in proofs(t,r))==(3296,3542,3664)
    assert window((t,r))==({(0,0):(2620,2800,2884)},22)
    aligned = solve(t,r,2)
    assert aligned.bits==3664==len(stream(27,aligned.segments))
    render(t,r,'H',27,aligned.segments)
    for j,v in ((1,20),(2,27)):
        paired = declared(t,r,j)
        assert paired.bits==len(stream(v,paired.segments))
        assert 5*paired.bits-2*aligned.bits==bounds[j]
        k = paired.segments.index(body[0])
        assert paired.segments[k:k+2]==body
        assert len(stream(v,paired.segments[:k]))==(912,944)[j-1]
        render(t,r,'H',v,paired.segments)
        print('One pulse, fixed widths, H',27,v,aligned.bits,paired.bits,
              'both readers, equality',bounds[j])


def family():
    """Uniform grid bound with either tuned exit and at least one full pulse."""
    body = ((30,13,BODY[1][:-2]),(28,13,BODY[1][-2:]))
    assert whole(30,body[0][2])+whole(28,body[1][2])==BODY[0][2:]+GOAL
    assert tuple(len(stream(v,body)) for v in (1,10,27))==(212,216,220)
    assert all((30 if c=='·' else 29,13) in offers(c,True)[BODY[1][2*i:2*i+2]]
               for i,c in enumerate(BODY[0]))
    assert 12*(13+12+HEADER[13][2])==540
    exits = ((TAIL,1772,(1536,1672,1720)),(pieces('Q')[2],1812,(1568,1712,1760)))
    for tail,x,y in exits:
        # The next C++ scalar after the pulse forces a fresh declaration.
        t,r = tail
        assert t[:2]==GOAL and set(units_from(r[:4])[t[2]])=={(1,15)}
        aligned = solve(t,r,2)
        assert aligned.bits==x and all(e>0 for e,_,_ in aligned.segments)
        assert window(tail,(2,0))==({(0,0):y},10)
        print('Exit bytes',len(r),'wide aligned',x,'paired lower bounds',y)
    assert 871+212-28+min(y[0] for _,_,y in exits)>capacity(9,'L')
    bounds = {j:k+min(5*y[j]-2*x for _,x,y in exits) for j,k in ((1,1856),(2,2036))}
    assert bounds=={1:6672,2:7092}
    print('Minimum 5Y-2X with exit by width',bounds)
    tight(bounds,body)
    total = 0
    for level,n,a,b,x,y in ROWS:
        head,cycle,tail = pieces(level)
        t,r = sample((head,cycle,tail),n)
        assert cycle==BODY and n>=1 and any(tail==entry[0] for entry in exits)
        assert solve(t,r,2).bits==x and capacity(a-1,level)<x<=capacity(a,level)
        paired = declared(t,r,1)
        assert paired.bits==y and capacity(b-1,level)<y<=capacity(b,level)
        parts = paired.segments
        k = next(i for i in range(len(parts)) if sum(len(u) for _,_,u in parts[:i])==len(head[1]))
        stem = parts[:k]
        assert parts[k:k+2*n]==body*n and parts[k+2*n][0]==15
        assert len(stream(10,stem))<=1121
        assert ''.join(whole(e,b''.join(z for _,_,z in g))
                       for e,g in groupby(stem,lambda v:v[0]))==head[0]+GOAL
        if head[0][0]=='€':
            assert stem[0][1:]==(4,b'\x80') and stem[0][0] in (21,23,24)
            stem = stem[1:]
        assert stem[0]==(15,13,b'\xa1\xb1')
        for e,m,z in stem:
            assert m in (4,8,13) and (m!=13 or all(
                z[q:q+2] in COPYABLE for q in range(0,len(z),2)))
        threshold = Fraction((4*b+17)**2,(4*a+17)**2)
        limits = {1:[],2:[]}
        count = 0
        for start in range(2,41):
            for end in range(1,start):
                if Fraction((4*end+17)**2,(4*start+17)**2)>=threshold:
                    continue
                count+=1
                j = band_of(end)
                if j:
                    gap = 5*capacity(end,level)-2*(capacity(start-1,level)+1)
                    assert gap<bounds[j]
                    limits[j].append((gap,start,end))
        total+=count
        print(level,'attained',a,b,x,y,'better pairs excluded',count,
              'largest gaps',[max(z,default=None) for z in limits.values()])
    assert total==2018


def example(short):
    """Render a complete symbol at both prices using the unique shortest raw entry."""
    t,r = sample((short,BODY,TAIL),33)
    assert (len(t),len(r))==(484,957)
    aligned = tuple(solve(t,r,b).bits for b in range(3))
    joint = tuple(declared(t,r,b).bits for b in range(3))
    assert aligned==(18728,20000,20868)==tuple(z['bits'] for z in proofs(t,r))
    assert joint==(9700,10104,10324)
    assert js(t,r)['implicit'] is None and (1,3) not in units_from(r[:4])[t[0]]
    assert window((t,r))==({(0,0):joint},22)
    print(len(t),'scalars',len(r),'bytes',aligned,joint)
    OUT.mkdir(exist_ok=True,parents=True)
    for name,build,v,prices in (('previous',certify,38,aligned),('paired',first,25,joint)):
        got,plan,png = build(t,r,'L')
        assert (got,plan.bits)==(v,prices[band_of(v)])
        assert all(prices[band_of(w)]>capacity(w,'L') for w in range(1,v))
        (OUT/f'{name}.png').write_bytes(png)
        (OUT/f'{name}.txt').write_text(t+'\n'+r.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
        print(name,v,'L',plan.bits,'both readers',flush=True)


def direct():
    rows = prefix_free()
    assert sum(map(len,rows.values()))==77006
    graph = index(rows)
    assert graph[0]==[('”','±',15,13,b'\xa1\xb1')]
    short = lengths(graph)
    for band,want in ((None,32),(0,871),(1,912),(2,944)):
        value,path = search(graph,GOAL,band)
        assert value==want
        text,data = check_path(GOAL,path,band,value)
        if band is None:
            assert (text[1:],data[1:])==short
            # These four copies can be chosen independently at every dot.
            for e,m,h in ((3,4,'b7'),(30,13,'a1a4'),(28,4,'a150'),(26,4,'c2b7')):
                x = bytes.fromhex(h)
                assert ('·',e,m,x) in rows['·'] and whole(e,x)=='·'
                changed = [(c,e,m,x) if c=='·' else (c,a,b,y) for c,a,b,y in path]
                assert check_path(GOAL,changed,None,32)[0][1:]==SHORT
            print('Verified all four independent dot spellings')
        if band in (1,2):
            assert (text,data)==HEAD
            assert solve(text[1:],data[1:],2).bits==1352
            assert solve(text[1:]+BODY[0],data[1:]+BODY[1],2).bits==1892
        print('Entry',band,value,text[1:],data[1:].hex())
    for band in (1,2):
        price(graph,band)
    return short


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    interrupted()
    example(direct())
    family()
