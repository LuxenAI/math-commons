"""Sharp bound for a reverse detour with 112 opening bits. See TURN112.md."""
from collections import Counter, defaultdict
from heapq import heapify, heappop, heappush
from math import inf
from pathlib import Path
from tempfile import TemporaryDirectory

from larger import tables
from cuts import proofs
from emit import stream
from mappings import CODECS, decode1, SHARED
from nojoin38 import Word, distances, word
from optimize import HEADER, band_of, capacity, certify, solve
from reverse_shrink import catalogue, DOT
from terminal83 import START

JOINS = 2
S,F = (30,13),(26,4)


def single(pages):
    # U is exactly C3 against C383. Count all the opening bits up front.
    results = {}
    for page,table in pages.items():
        inv = [Word(x[::-1],bytes([a]),v,d) for a,row in table.items() for x,v,d in row]
        possible = distances(inv,reverse=True,per_word=0)
        start = (*START,0)
        best = {start:120}
        heap = [(120,start)]
        while heap:
            cost,key = heappop(heap)
            if cost!=best[key]:
                continue
            q,v,d,u = key
            if q[0]<128:
                moves = [(q[1:]+q[:1],v,d,u)]
                price = cost
            else:
                moves = []
                price = cost+8
                for x,w,e in table.get(q[0],()):
                    used = u+bool(w&v)
                    if used>JOINS or d+e>3:
                        continue
                    r = q[1:]+x
                    if possible(r[::-1],3-d-e,0):
                        moves.append((r,w&v or w,d+e,used))
            for target in moves:
                if price<best.get(target,inf):
                    best[target] = price
                    heappush(heap,(price,target))
        if page!=22:
            assert len(best)==1
            continue
        for (q,v,d,u),cost in best.items():
            if DOT in q:
                assert d==3
                results[q,v,u] = cost
        print('Assignment 22, C states',len(best),'with intact pair',len(results),flush=True)
    return results


def index(path):
    full = defaultdict(lambda:defaultdict(list))
    partial = defaultdict(lambda:defaultdict(list))
    for line in path.read_text().splitlines():
        a,b,p,m,v,_ = line.split()
        x,y = bytes.fromhex(a),bytes.fromhex(b)
        label = int(p),int(m)
        v = int(v)
        native = len(x)==2 and (v & (1<<20) or v & (1<<29) and
                                (161<=x[0]<=164 or 176<=x[0]<=250))
        if len(x)>1 and not native:
            continue
        item = x,y,v
        if label[0] in (20,26,28,29,30):
            assert len(x)<=len(y)
        if label[0] not in (20,28):
            assert min(y)>=128
        full[label][y].append(item)
        for n in range(1,len(y)):
            partial[label][y[:n]].append(item)
    return full,partial


def advance(entries,label,lookups,*,single_byte=False,goal=False):
    # In S remember whether the marked dot was consumed. In D use the
    # same Boolean for whether the mandatory first word was consumed.
    # In F start with any high lead and test both types of closure.
    full,partial = (x[label] for x in lookups)
    terminal = {}
    def valid(q):
        if goal:
            return 0xc2<=q[0]<=0xef and min(q)>=128
        return not single_byte or min(q)>=128

    best = {(q,v,u,False):c for (q,v,u),c in entries.items() if valid(q)}
    heap = [(c,k) for k,c in best.items()]
    heapify(heap)
    def offer(target,c):
        if c<best.get(target,inf):
            best[target] = c
            heappush(heap,(c,target))

    while heap:
        cost,key = heappop(heap)
        if best[key]!=cost:
            continue
        q,v,u,active = key
        if q[0]<128:
            offer((q[1:]+q[:1],v,u,active),cost)
            continue
        if single_byte:
            groups = (full.get(q[:1],()),)
        else:
            groups = [full.get(q[:n],()) for n in range(1,min(3,len(q))+1)]
            groups.append(partial.get(q,()))
        for row in groups:
            for x,y,w in row:
                common = v&w
                used = u+bool(common)
                if used>JOINS:
                    continue
                price = cost+(8*len(y) if label[1]==4 else 13)
                z = q+x
                if len(z)<=len(y):
                    if goal and y.startswith(z):
                        end = y[len(z):],used
                        terminal[end] = min(terminal.get(end,inf),price)
                    continue
                if not z.startswith(y):
                    continue
                r = z[len(y):]
                flag = active or label!=S or y==DOT
                if not flag and DOT not in r:
                    continue
                if valid(r):
                    offer((r,common or w,used,flag),price)
    if goal:
        return terminal
    return {(q,v,u):c for (q,v,u,flag),c in best.items() if flag}


def bound(path):
    seed,pages = catalogue()
    assert seed==(0xa4,0xa1,False)
    lookups = index(path)
    heads = advance(single(pages),S,lookups)
    print('After the marked S',len(heads),flush=True)
    assert not advance(heads,F,lookups,goal=True)
    ends = {}
    for label in [(20,4),(20,8),(28,4),(29,4)]+[(p,4) for p in pages]:
        middle = advance(heads,label,lookups,single_byte=label[0] in pages)
        contacts = advance(middle,F,lookups,goal=True)
        print('Detour',label,'reachable',len(middle),'F ends',contacts,flush=True)
        if contacts:
            ends[label] = contacts
    assert [4*HEADER[4][i]+HEADER[13][i]+4*12 for i in range(3)]==[112,146,148]
    assert ends=={(4,4):{(b'\xbd',2):709}}
    return ends


def suffix(path,band):
    limit = (80,96,96)[band]
    choices=defaultdict(list)
    for line in path.read_text().splitlines():
        a,b,e,m,*_=line.split()
        x,y=bytes.fromhex(a),bytes.fromhex(b)
        e,m=int(e),int(m)
        assert 1<=len(x)<=3 and x[0]>=128
        if e in (26,28):
            assert all(x[i:i+len(y)]!=y for i in range(1,len(x)-len(y)+1))
        if e:
            choices[x].append((y,e,m))
    start=b'\xbd',26,4
    best={start:0}
    heap=[(0,start)]
    ends=Counter()
    counts=Counter()
    def offer(q,e,m,price):
        if price+8>limit:return
        if e in (26,28) and price+32>limit:return
        key=q,e,m
        if best.get(key,inf)>price:
            best[key]=price
            heappush(heap,(price,key))
    partial=defaultdict(list)
    for x,row in choices.items():
        for i in range(1,len(x)):
            partial[x[:i]].extend((x,y,e,m)for y,e,m in row)
    while heap:
        c,key=heappop(heap)
        if c!=best[key]:continue
        q,p,h=key
        counts[p]+=1
        if q[0]<128:
            offer(q[1:]+q[:1],p,h,c)
            continue
        moves=[]
        for k in range(1,min(3,len(q))+1):
            x=q[:k]
            moves.extend((x,y,e,m) for y,e,m in choices.get(x,()))
        moves.extend(partial.get(q,()))
        for k in range(2,min(4,len(q))+1):
            if decode1(q[:k],'utf8'):
                moves.append((q[:k],q[:k],26,4))
        for x,y,e,m in moves:
            price=c+12*(p!=e)+HEADER[m][band]*((p,h)!=(e,m))+(8*len(y)if m==4 else 13)
            if price>limit:continue
            z=q+y
            if len(z)<=len(x):
                if x.startswith(z):ends[price,x[len(z):]]+=1
            elif z.startswith(x):
                offer(z[len(x):],e,m,price)
    assert sum(counts.values())==len(best)
    assert ends=={(limit,b''):24}
    assert len(best)==(4104,11595,11190)[band]
    print('Suffix states',len(best),'ending offers by charge and residual',ends)



TEXT = 'ÃѓууггУУГ§¤э¤§п¤эп¤н„Ѓ¤Э„Ј¤Н„Ё¤Ѕ„·ĽĽˇĽźĄŚĽŽĽŚźŽźŚŽŽŽŚŹŽŹŚĘŽĘŚĆ´ĆŚŴæпｽЅĄĀ\u00a0'
RAW = bytes.fromhex('c383f3f3e3e3d3d3c3a7a4fda4a7efa4fdefa4ed8481a4dd84a3a4cd84a8'
                    'a4bd84a1a4a5a5b7a5bca1a6a5aea5a6bcaebca6aeaeaea6acaeaca6caae'
                    'caa6c6b4c6a6c5b4c3a6d0bfefbdbda5c0c2a0')
SIZES = '2111111121121111121111111111111111112111111111111111111111111111111111112'


def examples():
    # Reconstruct the strict words independently of both optimization runs.
    assert (len(TEXT),len(RAW),len(SIZES))==(73,79,73)
    specs = [(0,1),(22,32),(30,1),(4,31),(26,4),(7,1),(15,3)]
    expanded = []
    i = j = v = d = u = 0
    emitted = b''
    for page,length in specs:
        part = b''
        for _ in range(length):
            c = TEXT[i]
            x = RAW[j:j+int(SIZES[i])]
            y = SHARED[c] if page==30 else c.encode(CODECS[page or 3])
            r = word(c,x,y)
            assert y and r.v
            u+=bool(v&r.v)
            v = v&r.v or r.v
            d+=r.d
            i+=1
            j+=len(x)
            part+=y
            emitted+=y
            if i<69:
                assert RAW[:j].startswith(emitted) and j>len(emitted)
            elif i==69:
                assert emitted==RAW[:j]+b'\xbd' and (u,d)==(2,3)
            elif i<73:
                assert emitted.startswith(RAW[:j]) and len(emitted)>j
        expanded.append((page,13 if page==30 else 4,part))
    assert j==len(RAW) and emitted==RAW
    assert len(stream(1,expanded[:5]))==709 and len(stream(1,expanded))==789
    dest = Path('out/turn112')
    dest.mkdir(exist_ok=True,parents=True)
    for use,name,costs,grids in [(False,'strict',(2333,2890,2894),(12,14,17,20)),
                                 (True,'expanded',(789,839,841),(5,6,8,9))]:
        assert tuple(z['bits'] for z in proofs(TEXT,RAW,use))==costs
        for b,total in enumerate(costs):
            plan = solve(TEXT,RAW,b,use)
            assert plan.bits==total
            if use:
                assert plan.segments==tuple(expanded)
                assert len(stream((1,10,27)[b],expanded[:5]))==(709,743,745)[b]
        print(name,'bits',costs)
        for level,version in zip('LMQH',grids):
            v,plan,image = certify(TEXT,RAW,level,use)
            assert v==version and plan.bits==costs[band_of(v)]
            assert all(costs[band_of(w)]>capacity(w,level) for w in range(1,v))
            (dest/f'{level}-{name}.png').write_bytes(image)
            (dest/f'{level}-{name}.txt').write_text(TEXT+'\n'+RAW.hex()+'\n'+''.join(
                f'{p} {m} {x.hex()}\n' for p,m,x in plan.segments))
            print(name,v,level,plan.bits,'both readers',flush=True)


def verify():
    with TemporaryDirectory() as folder:
        path = Path(folder)/'rules'
        tables(path)
        bound(path)
        for band in range(3):
            suffix(path,band)
    examples()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
