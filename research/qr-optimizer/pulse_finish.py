"""Exit certificate following a full pulse. See PULSE_FINISH.md."""
from collections import defaultdict, deque
from heapq import heappop, heappush
from pathlib import Path
from subprocess import run

from mappings import HANZI, PLAIN, SHARED
import multi_lead
from optimize import HEADER, offers, capacity
from lead_setup import index
from pulse_head import GOAL, copy, end, prefix_free, products
from pulse import BODY
from pulse_records import ROWS
from short_lead import END, unpack, words

TMP = Path('.tmp')


def traverse():
    """Filter only Hanzi pairs lacking a declared aligned spelling."""
    skip = set(PLAIN)-set(HANZI)-set(SHARED)
    assert len(skip)==12 and all(not any(e>0 for e,m in offers(c,True)[PLAIN[c]])
                                  for c in skip)
    missing = {ord(c) for c in skip}
    data = (TMP/'lead-actions.bin').read_bytes()
    actions = TMP/'finish-actions.bin'
    record = multi_lead.RECORD
    with actions.open('wb') as f:
        for row in record.iter_unpack(data):
            if row[6]!=13 or row[2] not in missing:
                f.write(record.pack(*row))
    binary = TMP/'pulse-finish'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'pulse_finish.cpp','-o',binary],check=True)
    path = TMP/'finish-edges.txt'
    run([binary,actions,path],check=True)
    rows = defaultdict(set)
    for line in path.read_text().splitlines():
        v,u,e,m,c = map(int,line.split())
        start = unpack(v,3)
        if not m:
            assert not c and not e
            c = ord(start[1][0])
        assert c and not chr(c).isascii() and m in (0,4,8,13)
        rows[start].add((unpack(u,3),(chr(c),e,m)))
    result = {v:sorted(row) for v,row in words(rows).items()}
    assert (len(result),sum(map(len,result.values())))==(2529,18218)
    return result


def charge(a,h,e,m,r,j):
    return (8*len(r) if m==4 else 13)+12*(a!=e)+HEADER[m][j]*((a,h)!=(e,m))


def lower(rows,j):
    """Ordinary length and bit prices independent of aligned parsing."""
    root = (0,GOAL),28,13
    distances = {root:(0,0,0)}
    todo = deque([root])
    while todo:
        v,a,h = k = todo.popleft()
        n,b,y = distances[k]
        for u,_,e,m,r in rows.get(v,()):
            dst = u,e,m
            weight = charge(a,h,e,m,r,j)
            value = n+1,b+len(r),y+weight
            if dst in distances:
                value = tuple(map(min,distances[dst],value))
                if value==distances[dst]:
                    continue
            distances[dst] = value
            todo.append(dst)
    print('Exit floors by width',j,distances[END,26,13])
    return distances[END,26,13]


def through_pulse():
    """As in pulse_head.price, join the first period to each possible entry."""
    _,roots,actions = index(prefix_free())
    finishes = set()
    for v,u,dy,dx in products(roots,actions,1):
        yield v,u,dy,dx
        if end(u):
            finishes.add(u)
    for v in finishes:
        _,a,h,s = v
        dy = dx = 0
        for i,c in enumerate(BODY[0]):
            e,m = (30 if i<11 else 28),13
            r = BODY[1][2*i:2*i+2]
            s,t = copy(s,c,r)
            dx+=t
            dy+=charge(a,h,e,m,r,1)
            a,h = e,m
        yield v,'sink',dy,dx


def exit_links(rows,j):
    """Use the normalized wide copy vector immediately after a pulse."""
    initial = ((0,0,0),)
    for i,c in enumerate(BODY[0]):
        r = BODY[1][2*i:2*i+2]
        if not i:
            assert [v for v in offers(c,True)[r] if v[0]>0]==[(30,13)]
        initial,_ = copy(initial,c,r)
    assert initial==((29,4,3),(29,13,0))
    root = (0,GOAL),28,13,initial
    todo = deque([root])
    seen = {root}
    yield None,root,0,0
    while todo:
        k = todo.popleft()
        v,a,h,s = k
        if v==END:
            yield k,'sink',0,0
        for u,c,e,m,r in rows.get(v,()):
            z,dx = copy(s,c,r)
            assert z
            dst = u,e,m,z
            if dst not in seen:
                seen.add(dst)
                todo.append(dst)
            yield k,dst,charge(a,h,e,m,r,j),dx


def potential(links,expected):
    """Distances to the terminal. Check all integer differences independently."""
    ids = {None:0,'sink':1}
    ahead,back = defaultdict(list),defaultdict(list)
    for v,u,dy,dx in links:
        a,b = ids.setdefault(v,len(ids)),ids.setdefault(u,len(ids))
        w = 5*dy-2*dx
        ahead[a].append((b,w,dy))
        back[b].append((a,w))
    size = len(ids),sum(map(len,ahead.values()))
    dist = {1:0}
    pending = {1}
    todo = deque([1])
    while todo:
        b = todo.popleft()
        pending.remove(b)
        for a,w in back[b]:
            d = dist[b]+w
            if a not in dist or d<dist[a]:
                dist[a] = d
                if a not in pending:
                    pending.add(a)
                    todo.append(a)
    assert dist[1]==0 and (*size,dist[0])==expected
    for a,row in ahead.items():
        for b,w,dy in row:
            if b in dist:
                assert dist[a]<=dist[b]+w
    print('Product with endpoints',*size,'can finish',len(dist),
          'minimum 5Y-2X',dist[0],flush=True)
    return ahead,dist


def residues(ahead,dist):
    """Dijkstra on (state, Y mod 216) with the verified nonnegative charges."""
    settled = set()
    queue = [(0,0,0)]
    table = {}
    while queue:
        d,a,r = heappop(queue)
        if (a,r) in settled:
            continue
        settled.add((a,r))
        if a==1:
            table[r] = dist[0]+d
            if len(table)==216:
                break
        for b,w,dy in ahead[a]:
            s = (r+dy)%216
            if b in dist and (b,s) not in settled:
                heappush(queue,(d+w+dist[b]-dist[a],b,s))
    assert len(table)==216 and min(table.values())==dist[0]
    print('Residues',len(table),'range',min(table.values()),max(table.values()))
    return table


def proof():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    multi_lead.basic()
    multi_lead.catalogue()
    multi_lead.audit()
    rows = traverse()
    prices = tuple(lower(rows,j) for j in range(3))
    assert prices==((53,105,1509),(53,105,1627),(53,105,1681))
    assert 871+212-28+1509>capacity(9,'L')
    potential(exit_links(rows,2),(86754,634346,5056))
    head = residues(*potential(through_pulse(),(3038,26015,1856)))
    tail = residues(*potential(exit_links(rows,1),(86754,634346,4816)))
    combined = {}
    for a,h in head.items():
        for b,t in tail.items():
            for y in (0,40):
                r = (a+b+y)%216
                combined[r] = min(combined.get(r,10**9),h+t+3*y)
    assert len(combined)==216 and min(combined.values())==6672
    print('Least 5Y-2X per residue modulo 216')
    for start in range(0,216,12):
        print(start,*(combined[r] for r in range(start,start+12)))
    for level,n,a,b,x,y in ROWS:
        c = capacity(a-1,level)+1
        # The minimum across all 216 congruence classes.
        base = [(r,(d+2*c+4)//5) for r,d in combined.items()]
        bound = min(lo+(r-lo)%216 for r,lo in base)
        assert y==bound and c<=x<=capacity(a,level) and capacity(b-1,level)<y<=capacity(b,level)
        print(level,a,b,'X at least',c,'Y at least',bound,'residue',bound%216)


if __name__=='__main__':
    proof()
