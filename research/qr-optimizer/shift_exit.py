"""How a forward interval can end on Shift JIS. See SHIFT_EXIT.md."""
from collections import defaultdict
from heapq import heappop, heappush
from math import inf

from mappings import alphabet, units
from one_assignment import admissible
from optimize import HEADER
from round_witness import cost


ENTRIES=frozenset(map(bytes.fromhex,(
    'b7d4b3d7e997e9a1a4','dcc4bb8be6b3f3a1a4','dcc4bb8bf5b9f3a1a4',
    'dcc4bbc7f8b3f3a1a4','dcc4bbd4a2b9f3a1a4')))


def rules():
    pages=defaultdict(set)
    roots=defaultdict(set)
    for c,words in alphabet():
        if c.isascii():
            continue
        for e,y in units(c).items():
            if e not in (20,26,28,29):
                continue
            for x in words:
                d=cost(c,x)
                pages[e].add((x,y,d))
                if len(x)>len(y) and x.endswith(y):
                    assert d==2
                    roots[e].add(x[:-len(y)])
                if len(x)==3 and len(y)==1 and x[1:2]==y:
                    assert d==2
                    roots[e].add(x[:1])
    assert roots=={20:{b'\xef',b'\xef\xbd'},29:{b'\xe4'}}
    return pages


def backward(row):
    exact=defaultdict(set)
    overlap=defaultdict(set)
    for x,y,d in row:
        assert 1<=len(y)<=2
        exact[y].add((x,d))
        if len(y)==2 and len(x)>1 and x.endswith(y[:1]):
            overlap[y[1:]].add((x[:-1],d))

    def parents(q):
        if q[-1]<128:
            yield q[-1:]+q[:-1],0
        for x,d in exact[q[-1:]]:
            yield x+q[:-1],d
        if len(q)>1:
            for x,d in exact[q[-2:]]:
                yield x+q[:-2],d
        else:
            yield from overlap.get(q,())
    return parents


def closure(start,parents,expected):
    seen={start}
    todo=[start]
    while todo:
        q=todo.pop()
        assert not admissible(q)
        for r,_ in parents(q):
            if r not in seen:
                seen.add(r)
                todo.append(r)
    assert seen==set(map(bytes.fromhex,expected.split()))
    print('Aligned closure',sorted(q.hex() for q in seen))


def crossing(parents):
    buckets=[[] for _ in range(21)]
    buckets[2].append(b'\xef')
    known={}
    found=set()
    for d,layer in enumerate(buckets):
        while layer:
            q=layer.pop()
            if q in known:
                continue
            known[q]=d
            if (q.startswith(b'\xa4') or b'\xa1\xa4' in q) and admissible(q):
                assert d==20
                found.add(q)
            for r,f in parents(q):
                if d+f<=20 and r not in known:
                    buckets[d+f].append(r)
        if d in (2,10,15,18,19,20):
            print('d through',d,'states',len(known),'entries',len(found),flush=True)
        if d==19:
            assert len(known)==429609
    print('All entries at 20',sorted(q.hex() for q in found))
    assert len(known)==1055585
    assert found==ENTRIES
    return known,found


def shortest(row,dist,entries,band):
    # Follow only edges with d(q) = cost + d(r). Pay the entire opening.
    exact=defaultdict(list)
    longer=defaultdict(list)
    for x,y,d in row:
        exact[x].append((x,y,d))
        for i in range(1,len(x)):
            longer[x[:i]].append((x,y,d))
    queue=[(12,q,0) for q in sorted(entries)]
    seen=set()
    while queue:
        t,q,last=heappop(queue)
        if not q:
            print('Band',band,'minimum price on 20',t,'settled',len(seen))
            return t
        if (q,last) in seen:
            continue
        seen.add((q,last))
        if q[0]<128 and dist.get(q[1:]+q[:1])==dist[q]:
            heappush(queue,(t,q[1:]+q[:1],last))
        choices=list(longer.get(q,()))
        for i in range(1,min(3,len(q))+1):
            choices.extend(exact.get(q[:i],()))
        for x,y,d in choices:
            z=q+y
            if len(z)>len(x) and z.startswith(x):
                r=z[len(x):]
                if dist.get(r,inf)+d!=dist[q]:
                    continue
            elif len(z)<len(x) and x.startswith(z) and d==dist[q]:
                r=b''
            else:
                continue
            for m in ((4,8) if len(y)==2 else (4,)):
                bill=(8*len(y) if m==4 else 13)+(m!=last)*HEADER[m][band]
                heappush(queue,(t+bill,r,m))
    raise AssertionError('No reachable entry')


def verify():
    pages=rules()
    parents=backward(pages[20])
    closure(b'\xe4',backward(pages[29]),'e4 d1')
    closure(b'\xef\xbd',parents,'efbd bdef efbdbdef')
    dist,entries=crossing(parents)
    for b in range(3):
        assert shortest(pages[20],dist,entries,b)==(426,440,440)[b]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
