"""Bit and area ceilings at minimum pulse length. See PULSE_COMPACT.md."""
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path
from subprocess import run

from cuts import proofs
from earliest_dp import copy
from five_versions import sample
from lead_setup import index as entry_index
import multi_lead
from optimize import band_of, capacity, certify, solve
from paired import declared, first
from projection import js, units
from pulse_finish import charge
from pulse_head import prefix_free
from pulse_reach import ROTATED, TARGET, TMP, verify_path
from short_lead import END, index, neighbors, words
from transfer_floor import window

OUT = Path('out/pulse-compact')
START = ((0,0,0),),0,0
JOIN = ((29,4,5),(29,13,0)),30,13


def entries():
    """Descendant labels on the circular cuts of the target queue."""
    heads,roots,actions = entry_index(prefix_free())
    edges = defaultdict(set)
    todo = deque([()])
    seen = {()}
    while todo:
        q = todo.popleft()
        if q:
            c,g = q[0]
            for tail,e,m,w in actions(c,g):
                edges[q].add((q[1:]+tail,c,e,m,w))
        else:
            for c,d,e,m,w in heads:
                for g in (TARGET,TARGET[::-1]):
                    if d in roots(g):
                        edges[q].add((((d,g),),c,e,m,w))
        for u,*_ in edges[q]:
            if u not in seen:
                seen.add(u)
                todo.append(u)
    assert (len(seen),sum(map(len,edges.values())))==(103,918)
    goal, = [k for k in seen if ''.join(c for c,g in k)==TARGET]
    return edges,goal


def exits(path,extra=0):
    """Restore all labels on the retained shortest exit keys."""
    allowed = set()
    for line in path.read_text().splitlines():
        p,*s = map(int,line.split())
        allowed.add((p,''.join(map(chr,s))))
    data = (TMP/'lead-actions.bin').read_bytes()
    positions = index(data,False)
    rows = defaultdict(set)
    for v in allowed:
        for u,w in neighbors(v,False,data,positions):
            if u in allowed:
                rows[v].add((u,w))
    labels = words(rows)
    size = len(allowed),max(len(q) for p,q in allowed),sum(map(len,rows.values()))
    assert extra in (0,1)
    expected,n = (((227,3,564),1007),((229,3,572),1018))[extra]
    assert size==expected and sum(map(len,labels.values()))==n
    assert labels[0,TARGET]=={((0,'←”¤'),'·',15,13,b'\xa1\xa4')}
    assert all(m in (4,8,13) for row in labels.values() for _,_,_,m,_ in row)
    print('Retained peak',size[1],'moves',size[2],'labels',sum(map(len,labels.values())))
    return labels


def trim(row):
    """Keep only strictly increasing aligned maxima as paired price rises."""
    out = {}
    best = -1
    for y in sorted(row):
        if row[y][0]>best:
            out[y] = row[y]
            best = row[y][0]
    return out


def step(state,c,e,m,w):
    s,a,h = state
    dx,z = copy(s,c,w,1)
    return (z,e,m),dx,charge(a,h,e,m,w,1)


def frontiers(edges,start,goal,depth,initial,extra):
    """Price pairs by scalar excess and byte count, with a witness per pair."""
    reverse = defaultdict(set)
    for v,row in edges.items():
        for u,*_ in row:
            reverse[u].add(v)
    d = {goal:0}
    todo = deque([goal])
    while todo:
        u = todo.popleft()
        for v in reverse[u]:
            if v not in d:
                d[v] = d[u]+1
                todo.append(v)
    assert d[start]==depth
    current = {(start,initial,0):{0:(0,'',b'')}}
    final = defaultdict(dict)
    for length in range(depth+extra+1):
        nxt = defaultdict(dict)
        for (v,k,n),vals in current.items():
            if v==goal:
                x0 = y0 = 0
                z = k
                if initial==START:
                    for i,c in enumerate(ROTATED[0]):
                        w = ROTATED[1][2*i:2*i+2]
                        z,dx,dy = step(z,c,28 if c=='℃' else 30,13,w)
                        x0+=dx
                        y0+=dy
                    assert z==JOIN
                out = final[length-depth,n]
                for y,(x,t,r) in vals.items():
                    out[y+y0] = max(out.get(y+y0,(-1,)),(x+x0,t,r))
            for u,c,e,m,w in edges.get(v,()):
                if length+1+d.get(u,10**9)>depth+extra:
                    continue
                key,dx,dy = step(k,c,e,m,w)
                bag = nxt[u,key,n+len(w)]
                for y,(x,t,r) in vals.items():
                    bag[y+dy] = max(bag.get(y+dy,(-1,)),(x+dx,t+c,r+w))
        current = {k:trim(v) for k,v in nxt.items()}
    return {k:trim(v) for k,v in final.items()}


def shortest(edges,start,goal,depth,initial):
    rows = frontiers(edges,start,goal,depth,initial,0)
    return {n:row for (i,n),row in rows.items() if i==0}


def merge(fronts,depth):
    out = {}
    for vals in fronts.values():
        for y,item in vals.items():
            out[y] = max(out.get(y,(-1,)),item)
    result = trim(out)
    print('Scalars',depth,'(Y,X)',[(y,r[0]) for y,r in result.items()])
    return result


def byte_limits(head,tail):
    rows = defaultdict(list)
    for i,left in head.items():
        for j,right in tail.items():
            for y,a in left.items():
                for z,b in right.items():
                    rows[i+24+j].append((y+z,a[0]+b[0]))
    assert sorted(rows)==list(range(172,190))
    floors = [min(y for y,x in rows[n]) for n in sorted(rows)]
    ceilings = [max(x for y,x in rows[n]) for n in sorted(rows)]
    assert floors[:11]==[2972,2915,2858,2801,2774,2747,2720,2693,2666,2650,2635]
    assert ceilings==[3007+8*k for k in range(18)]
    assert min(floors[:6])>capacity(19,'H') and max(ceilings[:6])<=capacity(20,'H')
    assert min(floors[:8])>capacity(13,'M')
    threshold = max(x for n in range(172,181) for y,x in rows[n] if y<=capacity(13,'M'))
    assert threshold==2936<=capacity(12,'L')
    assert max(x-y for n in range(172,182) for y,x in rows[n])==362
    print('Bytes 172 to 189, minimum Y bounds',floors)
    print('At most 180 bytes, Y at most',capacity(13,'M'),'requires X at most',threshold)
    pieces = head[51][1036][1:],ROTATED,tail[106][1623][1:]
    text,raw = sample(pieces,1)
    assert (len(text),len(raw))==(91,181)
    verify_path(pieces,declared(text,raw,1))
    witness('first',text,raw,2979,2659,[('L',13,12),('M',15,13),('Q',18,17),('H',20,19)])


def limits(head,tail):
    prices = [(a+b,head[a][0]+tail[b][0]) for a in head for b in tail]
    assert (len(head),len(tail))==(9,14)
    bounds = min(y for y,x in prices),max(x for y,x in prices),max(x-y for y,x in prices)
    assert bounds==(2635,3143,380)
    assert bounds[0]-8*91>capacity(9,'L')
    assert max(x for y,x in prices if y<=capacity(19,'H'))==3079
    print('Minimum Y, maximum X, maximum X-Y',bounds)
    for level,target in zip('LMQH',((13,12),(15,13),(18,17),(20,19)),strict=True):
        def version(bits):
            return next(v for v in range(10,27) if capacity(v,level)>=bits)
        def rate(y,x):
            a,b = version(x),version(y)
            return Fraction((17+4*b)**2,(17+4*a)**2),a,b
        best = min(rate(y,x) for y,x in prices)
        assert best==rate(2667,3047) and best[1:]==target
        print(level,'best grids',*target,'area ratio',best[0])


def witness(tag,text,raw,x,y,levels,folder=OUT):
    """Certify fixed-input prices independently and read every rendered pair."""
    assert js(text,raw)['implicit'] is None and (1,3) not in units(raw[:4])[text[0]]
    aligned = tuple(r['bits'] for r in proofs(text,raw))
    joint = window((text,raw))[0][0,0]
    assert aligned==tuple(solve(text,raw,i).bits for i in range(3))
    assert joint==tuple(declared(text,raw,i).bits for i in range(3))
    print(tag,len(text),'scalars',len(raw),'bytes',aligned,joint,flush=True)
    folder.mkdir(exist_ok=True,parents=True)
    for level,a,b in levels:
        for name,build,v,prices,amount in (
                ('previous',certify,a,aligned,x),('paired',first,b,joint,y)):
            got,plan,png = build(text,raw,level)
            assert all(prices[band_of(k)]>capacity(k,level) for k in range(1,v))
            assert (got,plan.bits)==(v,amount) and amount==prices[band_of(v)]
            dest = folder/f'{tag}-{level}-{name}'
            dest.with_suffix('.png').write_bytes(png)
            dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
                f'{e} {m} {z.hex()}\n' for e,m,z in plan.segments))
            print(name,v,level,amount,'both readers',flush=True)


def examples(head,tail):
    for tag,a,b,levels in (
            ('saving',1021,1646,[('L',13,12),('M',15,13),('Q',18,17),('H',20,19)]),
            ('minimum',1021,1614,[('M',15,13)]),
            ('threshold',1021,1702,[('H',20,19)]),
            ('maximum',1301,1774,[('H',21,20)])):
        pieces = head[a][1:],ROTATED,tail[b][1:]
        text,raw = sample(pieces,1)
        assert len(text)==91
        verify_path(pieces,declared(text,raw,1))
        witness(tag,text,raw,head[a][0]+tail[b][0],a+b,levels)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    multi_lead.basic()
    multi_lead.catalogue()
    multi_lead.audit()
    binary = TMP/'pulse-compact'
    path = TMP/'pulse-compact.keys'
    run(['g++','-O3','-Wall','-Wextra','-std=c++20','-D_GLIBCXX_ASSERTIONS',
         'pulse_reach.cpp','-o',binary],check=True)
    run([binary,'24','53','437','depth_potential.txt',TMP/'lead-actions.bin',
         TMP/'lead-copy.bin',path],check=True)
    edges,goal = entries()
    left = shortest(edges,(),goal,26,START)
    right = shortest(exits(path),(0,TARGET),END,53,JOIN)
    head = merge(left,26)
    tail = merge(right,53)
    limits(head,tail)
    examples(head,tail)
    byte_limits(left,right)


if __name__=='__main__':
    verify()
