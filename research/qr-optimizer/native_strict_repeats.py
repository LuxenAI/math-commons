"""Classify strict shifts with eight repeats at completed lead three."""
from collections import Counter, defaultdict, deque
from csv import DictReader, writer
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from emit import render, stream
from hanzi_bound import version
from native_exact import shortest
from native_limit import table
from native_pair import cells
from native_peak import route_peak
from native_strict_peak import save
from native_tuned import follow
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'
DATA = OUT/'native-strict-repeats.csv'
FILES = OUT/'native-strict-repeats.zip'
# Length, aligned version, reduced version, optimized wide bits
EXAMPLES = [(317,30,29,12625),(321,30,29,12741),(355,32,31,13903),
            (483,38,35,18387),(509,39,36,19301),(529,40,37,19993)]


def strict():
    rows = list(table())
    chars = {(m,w):chr(c) for p,c,r,t,e,m,w in rows if c}
    for p,c,r,t,e,m,w in rows:
        z = chars[m,w]
        x,y = t&65535,t>>16
        if z!='·' and 183 not in (x,y):
            assert c==0 or c==ord(z)
            yield p,c,r,x,y,(z,e,m,w)


def cover(rows,*,ten=False):
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        program,states = temp/'cut',temp/'residuals'
        run(['g++','-O3','-std=c++17',ROOT/'native_strict_repeats.cpp','-o',program],check=True)
        data = ''.join(f'{p} {c} {r} {x} {y} {e} {m}\n'
                       for p,c,r,x,y,(_,e,m,_) in rows)
        log = check_output([program,states]+(['ten'] if ten else []),text=True,input=data)
        print(log,end='')
        found = {tuple(map(int,line.split())) for line in states.read_text().splitlines()}
        assert len(found)==(296571 if ten else 17477) and (0,177) in found and (0,) in found
        return found


def graph(rows,allowed):
    # Residual tuples hold a prefix index followed by queued scalars.
    rules = defaultdict(list)
    keys = {(q[0],q[1] if len(q)>1 else 0) for q in allowed}
    for p,c,r,x,y,cell in rows:
        if (p,c) in keys:
            out = (x,y) if y else (x,) if x else ()
            rules[p,c].append((r,out,cell))
    adj = {(-1,):[((0,177),('”',15,13,b'\xa1\xb1'))]}
    for q in allowed:
        adj[q] = []
        for r,out,cell in rules[q[0],q[1] if len(q)>1 else 0]:
            v = (r,)+q[2:]+out
            if v in allowed:
                adj[q].append((v,cell))
        adj[q].sort()
    ten = len(allowed)==296571
    assert not adj[(0,)] and (ten or sum(map(len,adj.values()))==50852)
    states = [((-1,),0,0)]
    index = {states[0]:0}
    edges = []
    ends = []
    for u,(q,a,b) in enumerate(states):
        if q==(0,):
            ends.append(u)
        for v,cell in adj[q]:
            _,e,m,_ = cell
            key = v,e,m
            if key not in index:
                index[key] = len(states)
                states.append(key)
            y = 13+12*(a!=e)+(16+4*(m==13))*((a,b)!=(e,m))
            edges.append((u,index[key],int(b==m),y,cell))
    assert len(ends)==1
    assert (len(states),len(edges))==((867504,2555458) if ten else (50853,149626))
    return len(states),ends[0],edges


def distances(size,root,edges,price,reverse):
    adj = [[] for _ in range(size)]
    a,b = (1,0) if reverse else (0,1)
    for edge in edges:
        adj[edge[a]].append(edge)
    dist = [10**9]*size
    via = [None]*size
    dist[root] = 0
    queue = deque([root])
    active = {root}
    while queue:
        u = queue.popleft()
        active.remove(u)
        for edge in adj[u]:
            v = edge[b]
            d = dist[u]+price(edge)
            if d<dist[v]:
                dist[v],via[v] = d,edge
                if v not in active:
                    queue.append(v)
                    active.add(v)
    assert dist[root]==0
    assert all(dist[t[b]]<=dist[t[a]]+price(t) for t in edges)
    return dist,via


def supports(size,end,edges):
    f,_ = distances(size,0,edges,lambda t:t[2],False)
    g,_ = distances(size,end,edges,lambda t:t[2],True)
    assert f[end]==g[0]==8
    tight = [t for t in edges if f[t[0]]+t[2]+g[t[1]]==8]
    n = sum(x+y==8 for x,y in zip(f,g))
    assert (n,len(tight))==(37109,57021)
    print('Eight repeats, states',n,'edges',len(tight))
    # Check minimum a*Y - b*n and recover extremizers.
    walks = {}
    for a,b,low in ((0,-1,317),(1,0,12625),(1,34,1827),(1,35,1478)):
        d,via = distances(size,end,tight,lambda t:a*t[3]-b,True)
        assert d[0]==low
        print('Support',a,b,low)
        if a:
            u = 0
            walk = []
            while u!=end:
                edge = via[u]
                walk.append(edge[4])
                u = edge[1]
                assert len(walk)<=size
            walks[len(walk)] = walk
    assert set(walks)=={317,321,355}
    return tight,d,walks


def small_excess(end,tight,d):
    # Keep only prefixes within eight bits of the sharp slope-35 inequality.
    out = defaultdict(list)
    for u,v,_,y,cell in tight:
        weight = y-35+d[v]-d[u]
        assert weight>=0
        if weight<=8:
            out[u].append((v,weight,cell))
    layer = {0:(0,None)}
    walks = {}
    count = 0
    for n in range(1,530):
        nxt = {}
        for u,(cost,trace) in layer.items():
            for v,weight,cell in out[u]:
                z = cost+weight
                if z<=8 and (v not in nxt or z<nxt[v][0]):
                    nxt[v] = z,(cell,trace)
        layer = nxt
        count += len(layer)
        if n in (483,509,529):
            cost,trace = layer[end]
            assert cost=={483:4,509:8,529:0}[n]
            walk = []
            while trace:
                cell,trace = trace
                walk.append(cell)
            walks[n] = walk[::-1]
    print('Labels through eight excess bits',count)
    return walks


def check_sample(z,n,v,u,y,walk):
    text = ''.join(t[0] for t in walk)
    raw = b''.join(t[3] for t in walk)
    data = list(cells(text,raw))
    assert len(walk)==n and '·' not in text and follow(walk)==('',3)
    assert data==[(m,c,w) for c,_,m,w in walk]
    assert sum(a[2]==b[2] for a,b in zip(walk,walk[1:]))==8
    proposed = [(e,m,b''.join(t[3] for t in part))
                for (e,m),part in groupby(walk,key=lambda t:t[1:3])]
    assert len(stream(u,proposed))==y and u>=27
    x = 43*n-238
    key = f'L-{n}'
    save(z,key+'.txt',text+'\n'+raw.hex()+'\n')
    for aligned,label,k,bits in ((True,'aligned',v,x),(False,'best',u,y)):
        plans = [shortest(text,data,b,aligned=aligned) for b in range(3)]
        assert version([p.bits for p in plans],'L')==k
        p = plans[2]
        assert p.bits==bits and route_peak(text,raw,p)==(0 if aligned else 3)
        assert len(stream(k,p.segments))==bits
        save(z,key+'-'+label+'.png',render(text,raw,'L',k,p.segments))
        save(z,key+'-'+label+'.segments',
             ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in p.segments))
    print('L',v,'to',u,'length',n,'prices',x,y)


def length_floor(v,e,repeats):
    # X at the preceding widths cannot exceed a*n - (a-13)*repeats + 2.
    a = 41 if v<=27 else 43
    return (capacity(v-1,e)+1+(a-13)*repeats-2+a-1)//a


def floor8(v,u,e):
    n = max(317,length_floor(v,e,8))
    return max(12625,34*n+1827,35*n+1478)-(2*n if u<27 else 0)


def compare():
    # For n >= 317 the middle lower bound is already above 26-L.
    assert 32*317+1827>max(capacity(26,e) for e in 'LMQH')
    trials = [(1-Fraction((17+4*u)**2,(17+4*v)**2),e,v,u)
              for e in 'LMQH' for v in range(28,41) for u in range(27,v)
              if floor8(v,u,e)<=capacity(u,e)]
    assert max(trials)[1:]==('L',38,35)
    assert [(e,v,u) for _,e,v,u in trials if v-u>=3]==[
        ('L',38,35),('L',39,36),('L',40,37)]
    print('Maximum area saving at eight repeats',max(trials))
    with (OUT/'native-strict-length.csv').open(encoding='ascii') as f:
        rows = list(DictReader(f))
    exact = Counter()
    margins = []
    assert len(rows)==97
    with DATA.open('w',encoding='ascii',newline='') as f:
        csv = writer(f,lineterminator='\n')
        csv.writerow(('level','aligned_version','destination_version','minimum_cells_lead_two',
                      'eight_repeat_bit_floor','eight_repeat_bit_miss','length_floor_lead_three'))
        for r in rows:
            e = r['level']
            v,u,n = map(int,(r['aligned_version'],r['minimum_version'],r['minimum_cells']))
            assert 10<=u<v
            floor = floor8(v,u,e)
            gap = floor-capacity(u,e)
            assert gap>0
            margins.append((gap,e,v,u))
            bound = length_floor(v,e,9)
            assert bound<=n
            exact[e] += int(bound==n)
            csv.writerow((e,v,u,n,floor,gap,bound))
    assert min(margins)==(645,'L',32,29)
    assert [exact[e] for e in 'LMQH']==[19,20,15,10]
    print('Smallest eight-repeat miss',min(margins))
    print('Sharp lengths at lead three',sum(exact.values()),dict(exact))
    # 39-L to 34-L is a more restrictive destination than 35-L.
    assert floor8(39,34,'L')>capacity(34,'L')
    assert length_floor(39,'L',9)==509 and length_floor(39,'L',5)==507
    print('39-L to 34-L length floors at leads three and four',509,507)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = list(strict())
    assert len(rows)==167358
    allowed = cover(rows)
    size,end,edges = graph(rows,allowed)
    del rows
    tight,d,walks = supports(size,end,edges)
    walks.update(small_excess(end,tight,d))
    with ZipFile(FILES,'w') as z:
        for item in EXAMPLES:
            check_sample(z,*item,walks[item[0]])
    compare()


if __name__=='__main__':
    verify()
