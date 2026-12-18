"""Exact bit minima for peak lead two at any length and at 65+. See CORE_PEAK.md."""
from collections import defaultdict
from heapq import heappop, heappush
from itertools import groupby
from pathlib import Path

from core_bits import END, MARK, Edges, decode, fee, key, mode
from core_floor import js
from emit import render, stream
from joint_floor import whole
from optimize import HEADER, capacity
from queue_cost import read

EXTRA = 16
OUT = Path(__file__).resolve().parent/'out'/'core-peak'


def edges(g,k,back):
    # core_bits drops self-loops. Here a longer path can be relevant.
    yield from g.adjacent(k,back)
    a,p,q = decode(k)
    if q and not p and q[1:]+q[:1]==q:
        for y,d in g.rotations(q[0]):
            yield k,y,d
    for e,r,t,y,d in g.changes(a,p,q[:1]):
        if (e,r,q[1:]+t)==(a,p,q):
            yield k,y,d


def opening(g,h,base):
    # Count the initial ”, cap the count at nine, and allow arbitrary lead.
    heap = [(25+h[13],key(0,b'','±'),mode(15,13),1)]
    seen = set()
    found = {}
    while heap:
        d,k,x,n = heappop(heap)
        if (k,x,n) in seen:
            continue
        seen.add((k,x,n))
        if k==key(0,b'','∥'):
            found.setdefault(n,d)
        for v,y,w in edges(g,k,False):
            cost = d+fee(h,x,y)+w
            if cost<base+EXTRA:
                heappush(heap,(cost,v,y,min(9,n+1)))
    print('Approach through',base+EXTRA-1,'bits, counts and minima',sorted(found.items()))
    assert min(found.values())==base and 9 not in found


def frontier(g,h,starts,limit,back,cap):
    # A state key is an adjacent mode/page label, the peak flag,
    # and the entire decoder state (unfinished page, prefix, queue).
    rows = [{} for _ in range(limit+1)]
    for c,m,d,n in starts:
        rows[d][m.to_bytes(2,'little')+b'\0'+key(0,b'',c)] = n
    history = {}
    best = {}
    for d,row in enumerate(rows):
        for z,n in row.items():
            visits = history.get(z,())
            if visits and (d>=visits[0][0]+EXTRA or n<=visits[-1][1]):
                continue
            k = z[2:]
            x = int.from_bytes(z[:2],'little')
            if k in best and d>=best[k]+12+h.get(x%16,0)+EXTRA:
                continue
            history[z] = visits+((d,n),)
            best.setdefault(k,d)
            for q,y,w in edges(g,k[1:],back):
                cost = d+fee(h,x,y)+w
                if cost>limit:
                    continue
                size = (len(q)-q[1]-2)//2
                if cap is not None and size>cap:
                    continue
                t = (b'\1' if k[0] or size>=2 else b'\0')+q
                if t in best and cost>=best[t]+12+h[y%16]+EXTRA:
                    continue
                v = y.to_bytes(2,'little')+t
                prior = history.get(v,())
                if prior and (cost>=prior[0][0]+EXTRA or n+1<=prior[-1][1]):
                    continue
                rows[cost][v] = max(rows[cost].get(v,-1),n+1)
        row.clear()
    print('Reverse' if back else 'Forward','budget',limit,'states',len(history),
          'kept visits',sum(map(len,history.values())),flush=True)
    return history,best


def meeting(g,h,start,end,goal,left,cap):
    largest = 12+max(h[4]+24,h[8]+13,h[13]+13,h[2]+3)
    right = goal+largest-2-left
    backward,r = frontier(g,h,end,right,True,cap)
    g.graph.suffix.cache_clear()
    g.invert.cache_clear()
    forward,l = frontier(g,h,start,left,False,cap)
    meet = {k for k in l if b'\1'+k[1:] in r or (k[0] and b'\0'+k[1:] in r)}
    hits = defaultdict(list)
    for z,visits in forward.items():
        if z[2:] not in meet:
            continue
        x = int.from_bytes(z[:2],'little')
        for d,n in visits:
            hits[b'\1'+z[3:]].append((d,n,x))
            if z[2]:
                hits[b'\0'+z[3:]].append((d,n,x))
    joined = []
    for z,visits in backward.items():
        if z[2:] not in hits:
            continue
        y = int.from_bytes(z[:2],'little')
        for d,n in visits:
            for cost,k,x in hits[z[2:]]:
                rebate = 12*((x>>4)==(y>>4))+h.get(x%16,0)*(x==y)
                joined.append((cost+d-rebate,k+n))
    print('Flagged cut keys',len(meet),'joins',len(joined),
          'below',goal,sorted({v for v in joined if v[0]<goal}))
    return joined


def bounds(g,band):
    h = {m:HEADER[m][band] for m in HEADER}
    head = (188,194,200)[band]
    marker = 12+min(h[8]+13,h[4]+16)
    tail = (1658,1761,1831)[band]
    print('Band',band,'approach',head,'marker',marker,'suffix',tail,flush=True)
    opening(g,h,head)

    # Exclude reaching lead two before the marked block, regardless of
    # peak elsewhere. Unrestricted suffix floors come from CORE_BITS.md.
    first = [('±',mode(15,13),25+h[13],1)]
    flagged = meeting(g,h,first,[('∥',0,0,0)],700,320,None)
    assert all(price>=700 for price,n in flagged)
    unrestricted = (1292,1384,1444)[band]
    assert 700+unrestricted>=head+tail+EXTRA

    end = []
    for c in END:
        m = 8 if c=='豈' else 13
        end.append((c,mode(26,m),51+h[8]+h[13]*(1+(m==13)),3))
    rows = meeting(g,h,[('‖',0,0,0)],end,tail+EXTRA,(830,882,919)[band],2)
    assert min(price for price,n in rows)==tail
    assert all(price>=tail+EXTRA or n<56 for price,n in rows)
    return head+marker+tail


def witness(band,long):
    # Derive the three optimizing routes directly from the shared fixture.
    rows = Path('core_gap.txt').read_text(encoding='utf8').splitlines()
    path = [(c,int(e),int(m),bytes.fromhex(x)) for c,e,m,x in (r.split() for r in rows)]
    path[30] = path[28]
    path[28] = ('●',28,4,b'\xa1\xb4')
    if band==0:
        path[44] = ('′',26,4,'′'.encode())
    if long:
        assert path[55][0]=='襍'
        path.insert(55,('襍',20,4,b'\xe8\xb5'))
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    assert len(text)==64+int(long)
    assert all(row[0]==scalar for row,(_,scalar) in
               zip(path,js([(m,e,w) for c,e,m,w in path]),strict=True))

    done = ''
    lead = []
    marked = []
    for e,items in groupby(path,key=lambda word:word[1]):
        block = list(items)
        if block==[MARK]:
            marked.append((len(lead),len(done)-len(lead)))
        before = done
        p = b''
        for c,_,m,w in block:
            emitted,p = read(e,p,w)
            done += emitted
            assert text.startswith(done)
            lead.append(len(done)-len(lead)-1)
            assert p or lead[-1] or len(lead)==len(text)
        assert not p and done==before+whole(e,b''.join(w for c,a,m,w in block))
    assert done==text and min(lead)==0 and max(lead)==2 and (8,1) in marked
    segments = [(e,m,b''.join(x[-1] for x in group))
                for (e,m),group in groupby(path,key=lambda x:x[1:3])]
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segments]))==text
    price = len(stream((9,10,27)[band],segments))
    return price,text,raw,segments


def versions(long,floors):
    n = 64+int(long)
    for band,want in enumerate(floors):
        cost,text,raw,segs = witness(band,long)
        assert cost==want
        stem = OUT/f'{n}-band{band}'
        v = 10 if band<2 else 27
        png = render(text,raw,'L',v,segs)
        stem.with_suffix('.png').write_bytes(png)
        stem.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        stem.with_suffix('.segments').write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs))
        print(n,'scalars, band',band,'price',cost,'raw bytes',len(raw),
              'verified at',v,'L for',len(stream(v,segs)),'bits')
    cost,text,raw,segs = witness(1,long)
    for level,want in zip('LMQH',(10,11,14,16),strict=True):
        v = next(i for i in range(1,41)
                 if capacity(i,level)>=floors[int(i>=10)+int(i>=27)])
        assert v==want and len(stream(v,segs))==cost
        png = render(text,raw,level,v,segs)
        (OUT/f'{n}-{v}-{level}.png').write_bytes(png)
        print(n,'scalars, minimum',v,level,'previous',capacity(v-1,level),
              'capacity',capacity(v,level),'verified')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    g = Edges()
    floors = [bounds(g,b) for b in range(3)]
    assert floors==[1883,1994,2072]
    versions(False,floors)
    versions(True,[x+EXTRA for x in floors])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
