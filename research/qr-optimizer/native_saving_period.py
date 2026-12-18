"""Sharp middle-width QR savings by length and the smallest aligned price at equality."""
from collections import deque
from csv import writer
from hashlib import sha256
from zipfile import ZipFile

from native_length_cut import DATA as STATES
from native_limit import table
from native_open_length import graph,OUT
from native_residue import transitions
from native_strict_length import verify_input
from optimize import capacity

COST = (1988,1983,1982,1973,1968,1967,1980,1979,1992,1999,2012,2001)
DEFICIT = (904,878,852,882,856,830,860,834,808,860,834,930)
INITIAL = {79:(2051,1012),80:(2038,986),81:(2033,964),82:(2028,960)}
INF = (10**9,0)
FILES = OUT/'native-saving-period.zip'
DATA = OUT/'native-saving-period.csv'


def limits(n):
    """Return formal (saving, least P) at maximum saving on shifted inputs."""
    if n<79:
        raise ValueError('The formula starts at 79 cells')
    c,d = INITIAL.get(n,(COST[n%12],DEFICIT[n%12]))
    return 25*n-c,43*n-d


def last(r,e):
    """Last length in residue r attaining the formal maximum at widths 10..26."""
    top = (capacity(26,e)+DEFICIT[r])//43
    return top-(top-r)%12


def network():
    data = STATES.read_bytes()
    assert sha256(data).hexdigest()=='e2df17188486c43b36cd8128c70916737a74c93f19d2e3f519543a3a21d4a3e7'
    local = list(table())
    return graph(local,transitions(local,states=set(map(int,data.split()))),1,1)


def lower(net,ends,strict=False):
    """Minimum (25n+M-P, P-43n) in each length residue."""
    mod = 1 if strict else 12
    dist = [[INF]*mod for _ in net]
    dist[0][0] = (0,0)
    todo = deque([(0,0)])
    active = set(todo)
    while todo:
        u,i = todo.popleft()
        active.remove((u,i))
        j = (i+1)%mod
        b,d = dist[u][i]
        for v,x,y,cell in net[u]:
            if strict and cell[0]=='·':
                continue
            price = b+25+y-x,d+x-43
            if price<dist[v][j]:
                assert price[0]>=0 and price[1]>-10000
                dist[v][j] = price
                if (v,j) not in active:
                    todo.append((v,j))
                    active.add((v,j))

    # Check the complete lower-bound certificate. A finite label must
    # propagate to every possible edge, including those that leave a sink.
    assert dist[0][0]==(0,0)
    checks = 0
    for u,row in enumerate(dist):
        for i,(b,d) in enumerate(row):
            if (b,d)==INF:
                continue
            for v,x,y,cell in net[u]:
                if strict and cell[0]=='·':
                    continue
                assert dist[v][(i+1)%mod]<=(b+25+y-x,d+x-43)
                checks += 1
    ans = [min(dist[v][i] for v in ends) for i in range(mod)]
    print('No-dot' if strict else 'All cells','residue checks',checks,'floors',ans)
    return ans


def walks(net,ends,strict=False):
    """First layers via exact-length dynamic programming with explicit paths."""
    layer = {0:(0,0,(0,),())}
    for n in range(1,86 if strict else 107):
        nxt = {}
        for u,(b,p,route,path) in layer.items():
            for v,x,y,cell in net[u]:
                if strict and cell[0]=='·':
                    continue
                key = b+25+y-x,p+x
                if v not in nxt or key<nxt[v][:2]:
                    nxt[v] = (*key,route+(v,),path+((x,y,cell),))
        layer = nxt
        if n>=79:
            yield n,min(layer[u] for u in ends if u in layer)


def split(route,path):
    """Find a splice returning to the entire price and residual state."""
    assert len(route)==len(path)+1 and route[0]==0
    for i in range(len(path)-11):
        if route[i]!=route[i+12]:
            continue
        cycle = path[i:i+12]
        if (sum(r[0] for r in cycle),sum(r[1] for r in cycle))==(516,216):
            return path[:i],cycle,path[i+12:]
    raise AssertionError('Missing closed twelve-cell walk')


def first_version(p,e):
    assert capacity(9,e)<p<=capacity(26,e)
    return next(v for v in range(10,27) if p<=capacity(v,e))


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    net,ends = network()
    assert lower(net,ends)==list(zip(COST,(-d for d in DEFICIT)))
    assert lower(net,ends,True)==[(2088,-750)]
    strict = {n:b for n,(b,p,route,path) in walks(net,ends,True)}
    assert list(strict.values())==[2091,2098,2093,2088,2089,2102,2109]
    print('No-dot scores at lengths 79..85',list(strict.values()))
    seeds = {}
    for n,(b,p,route,path) in walks(net,ends):
        assert (25*n-b,p)==limits(n)
        assert route[-1] in ends
        if n>=95:
            seeds[n%12] = split(route,path)
    assert len(seeds)==12
    print('Checked all lengths 79..106 and twelve closed cycles')
    OUT.mkdir(exist_ok=True)
    with DATA.open('w',encoding='ascii',newline='') as f,ZipFile(FILES,'w') as z:
        out = writer(f,lineterminator='\n')
        out.writerow(('length_mod_12','B_floor','aligned_deficit','level','last_length',
                      'aligned_version','minimum_version','aligned_bits','minimum_bits','bits_saved'))
        for r in range(12):
            head,cycle,tail = seeds[r]
            for e in 'LMQH':
                n = last(r,e)
                q,rem = divmod(n-len(head)-len(tail),12)
                assert q>=0 and not rem
                walk = head+cycle*q+tail
                saving,p = limits(n)
                m = p-saving
                assert (len(walk),sum(a for a,b,c in walk),sum(b for a,b,c in walk))==(n,p,m)
                assert limits(n+12)[1]>capacity(26,e)
                v,u = first_version(p,e),first_version(m,e)
                assert 10<=u<v<=26
                out.writerow((r,COST[r],DEFICIT[r],e,n,v,u,p,m,saving))
                print('Residue',r,e,'last length',n,'versions',v,u,'bits',p,m,'saved',saving)
                assert verify_input(e,v,u,[row[-1] for row in walk],p,m,z,
                                    strict=False,key=f'{e}-{n}')==p
    assert len(z.namelist())==240


if __name__=='__main__':
    verify()
