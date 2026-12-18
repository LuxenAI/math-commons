"""Local sharp prices for strict shifts in a nine-step residual neighborhood."""
from collections import defaultdict,deque
from pathlib import Path

from native_limit import table
from native_strict_five import EXAMPLES,inputs
from optimize import capacity

ANCHORS = Path(__file__).with_name('native_strict_anchors.txt')
MASK = (1<<64)-1


def anchors():
    result = set()
    for line in ANCHORS.read_text(encoding='ascii').splitlines():
        p,*q = map(int,line.split())
        assert 0<=p<369 and len(q)+bool(p)<=4 and all(0<c<=65535 for c in q)
        for _ in range(1 if p or not q else len(q)):
            result.add(p<<64 | sum(c<<(16*i) for i,c in enumerate(q)))
            q = q[1:]+q[:1]
    assert len(result)==479
    return result


def neighborhood():
    local = list(table())
    chars = {(m,w):c for p,c,r,t,e,m,w in local if c}
    forward,reverse = defaultdict(list),defaultdict(list)
    for p,c,r,t,e,m,w in local:
        z = chars[m,w]
        if 183 in (z,t&65535,t>>16):
            continue
        forward[p,c].append((r,t,(chr(z),e,m,w)))
        reverse[r,t].append((p,c))
    assert sum(map(len,forward.values()))==167358

    # The low 64 bits form a queue with its first scalar at the low end.
    # A pending UTF-8 prefix consumes one position in this search.
    def successors(u):
        tail = (u&MASK)>>16
        shift = 16*((tail.bit_length()+15)//16)
        for r,t,label in forward.get((u>>64,u&65535),()):
            q = tail|(t<<shift)
            if q.bit_length()<=16*(4-bool(r)):
                yield (r<<64)|q,label

    def predecessors(u):
        q = u&MASK
        n = (q.bit_length()+15)//16
        for j in range(max(0,n-2),n+1):
            t = q>>(16*j)
            tail = q&((1<<(16*j))-1)
            for p,c in reverse.get((u>>64,t),()):
                if c or not tail:
                    if j+bool(c)+bool(p)<=4:
                        yield (p<<64)|(tail<<16)|c

    def expand(back):
        seen = layer = anchors()
        for _ in range(9):
            if back:
                layer = {v for u in layer for v in predecessors(u) if v not in seen}
            else:
                layer = {v for u in layer for v,_ in successors(u) if v not in seen}
            seen.update(layer)
        return seen

    left,right = expand(False),expand(True)
    allowed = left&right
    print('Forward',len(left),'backward',len(right),'common',len(allowed))
    assert (len(left),len(right),len(allowed))==(477866,386446,3902)
    # Also admit each residual along any displayed route, taking all
    # transitions among the resulting vertices, even across routes.
    for _,_,_,_,rows in inputs():
        assert rows[0]==('”',15,13,b'\xa1\xb1')
        u = 177
        for row in rows[1:]:
            assert u
            u, = {v for v,label in successors(u) if label==row}
            allowed.add(u)
        assert u==0
    print('Expanded',len(allowed))
    assert len(allowed)==3972 and {177,0}<=allowed
    adj = {-1:[(177,('”',15,13,b'\xa1\xb1'))]}
    seen = {-1}
    todo = [-1]
    rev = defaultdict(list)
    for u in todo:
        if u!=-1:
            adj[u] = [(v,l) for v,l in successors(u) if v in allowed]
        for v,_ in adj[u]:
            rev[v].append(u)
            if v not in seen:
                seen.add(v)
                todo.append(v)
    live = {0}
    todo = [0]
    for v in todo:
        for u in rev[v]:
            if u not in live:
                live.add(u)
                todo.append(u)
    graph = {u:[(v,l) for v,l in adj[u] if v in live] for u in live}
    assert len(graph)==3760 and sum(map(len,graph.values()))==10731
    return graph


def contains(graph,rows):
    """Check a single full shift supplied as (character, ECI, mode, bytes)."""
    u = -1
    for row in rows:
        v = {v for v,label in graph[u] if label==tuple(row)}
        if len(v)!=1:
            return False
        u, = v
    return u==0


def priced(graph):
    # Stretches before and after the first shift remember their last
    # mode. A complete return can lead straight into another shift.
    nodes = [(-1,0,0)]
    index = {nodes[0]:0}
    edges,ends = [],[]
    for u,e,m in nodes:
        options = []
        if u<=0:
            # Source -1, aligned prefix -2, aligned suffix -3, return 0.
            post = u in (0,-3)
            if post:
                ends.append(len(edges))
            options.extend([(-3 if post else -2,20,8),(-3 if post else -2,29,13),
                            (177,15,13)])
        else:
            options.extend((v,a,b) for v,(_,a,b,_) in graph[u])
        adj = []
        for v,a,b in options:
            state = v,a,b
            if state not in index:
                index[state] = len(nodes)
                nodes.append(state)
            h = 16 if b==8 else 20
            x = 13+(12+h)*(b!=m)
            y = 13+12*(a!=e)+h*((a,b)!=(e,m))
            adj.append((index[state],x,y))
        edges.append(adj)
    assert (len(edges),sum(map(len,edges)),len(ends))==(10736,31077,3)
    return edges,set(ends)


def potential(edges,ends,bonus,b):
    rev = [[] for _ in edges]
    for u,row in enumerate(edges):
        for v,x,y in row:
            rev[v].append((u,31*(y+bonus)-b*x))
    f = [10**12]*len(edges)
    todo = deque(ends)
    pending = set(ends)
    for v in ends:
        f[v] = 0
    while todo:
        v = todo.popleft()
        pending.remove(v)
        for u,w in rev[v]:
            if f[u]>f[v]+w:
                f[u] = f[v]+w
                if u not in pending:
                    pending.add(u)
                    todo.append(u)
    assert all(f[u]<=31*(y+bonus)-b*x+f[v]
               for u,row in enumerate(edges) for v,x,y in row)
    assert all(f[v]<=0 for v in ends)
    return f


def exclude(edges,ends,bonus,b,f,xmin,limit):
    # Process T = Y + bonus*n in increasing order. At a common vertex,
    # a prefix no more expensive and with no smaller X always dominates.
    layers = [{} for _ in range(limit+1)]
    layers[0][0] = 0
    best = [-1]*len(edges)
    count = 0
    for t,layer in enumerate(layers):
        for u,x in layer.items():
            if x<=best[u]:
                continue
            best[u] = x
            count += 1
            assert u not in ends or x<xmin
            for v,dx,dy in edges[u]:
                k,z = t+dy+bonus,x+dx
                if k>limit or z<=best[v] or 31*(limit-k)-b*(xmin-z)<f[v]:
                    continue
                if layers[k].get(v,-1)<z:
                    layers[k][v] = z
        layer.clear()
    print('X at least',xmin,'Y +',bonus,'n at least',limit+1,'labels',count)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    graph = neighborhood()
    print('Single shift vertices',len(graph),'edges',sum(map(len,graph.values())))
    edges,ends = priced(graph)
    print('Price vertices',len(edges),'edges',sum(map(len,edges)))
    costs = defaultdict(list)
    for key,_,_,_,rows in inputs():
        assert contains(graph,rows)
        x = y = a = b = 0
        for _,e,m,_ in rows:
            h = 16 if m==8 else 20
            x += 13+(12+h)*(b!=m)
            y += 13+12*(a!=e)+h*((a,b)!=(e,m))
            a,b = e,m
        n,X,Y,_,_,v,u = EXAMPLES[key]
        assert (len(rows),x,y)==(n,X,Y)
        level = key[0]
        assert capacity(v-1,level)<x<=capacity(v,level)
        assert capacity(u-1,level)<y<=capacity(u,level)
        costs[level,v].append((n,y))
        print('Covered',key,'cells',n,'wide prices',x,y)
    assert len(EXAMPLES)==12 and len(costs)==11
    for bonus,b,bound,starts in [(0,23,42484,sorted(costs)),(20,38,52022,[('L',39)])]:
        f = potential(edges,ends,bonus,b)
        assert f[0]==bound
        print('Bonus',bonus,'potential at source',bound)
        for level,v in starts:
            minimum = min(y+bonus*n for n,y in costs[level,v])
            exclude(edges,ends,bonus,b,f,capacity(v-1,level)+1,minimum-1)
    assert capacity(34,'L')+20*533==28188<minimum==28199
    # At length 534 the aligned price must jump to at least 21,642.
    possible = [13*534+30*r+2*d for r in range(1,535)
                for d in (-1,0,1) if (r+d)%2==0]
    assert min(x for x in possible if x>capacity(38,'L'))==21642
    exclude(edges,ends,20,38,f,21642,capacity(34,'L')+20*534)
    assert EXAMPLES['L-39-short'][:3]==(535,21627,17499)
    print('39-L to 34-L needs at least 535 cells in this graph')


if __name__=='__main__':
    verify()
