"""Raw byte minimum for the isolated parallel-sign event. See CORE_BYTES.md."""
from functools import cache
from itertools import combinations
from zlib import crc32

from core_floor import END, FIRST, MARK, Graph, boundaries, key, labels, turns


@cache
def charge(c):
    if c and (c.isascii() or 0xff61<=ord(c)<=0xff9f):
        return 1
    return 2


def audit(g):
    # Before any cyclic canonicalization, the consumed scalar (or an
    # empty queue) determines the raw length of a noncopy transition.
    for c,rows in g.forward.items():
        assert all(0 not in w and len(w)==charge(c) for e,m,w,t,r in rows)
    for (e,c),rows in g.words.items():
        assert all(0 not in w and len(w)==charge(c) for m,w in rows)
    for (a,p),rows in g.empty.items():
        # A hypothetical prefix 00 on 25 could accept packed ASCII.
        # No word can supply 00, and these moves end at full alignment.
        if (a,p)==(25,b'\0'):
            assert all(m==2 and not t and not r for c,e,m,w,t,r in rows)
        else:
            assert all(len(w)==charge('') for c,e,m,w,t,r in rows)


def decode(k):
    return k[0],k[2:k[1]+2],k[2+k[1]:].decode('utf-16-le')


def adjacent(g,state,back):
    a,p,q = state
    move = g.previous if back else g.next
    for v in ((q,) if p or len(q)<2 else set(turns(q,p))):
        for b,r,w in move(a,p,v):
            if not r and not w:
                continue
            if sum(map(g.inactive,w))!=int(b==20 and bool(r)):
                continue
            step = charge((w if back else v)[:1])
            if not r and len(w)>1:
                w = min(turns(w,r))
            yield step,key(b,r,w)


def layers(g,back,stop):
    # In reverse, the two starting queues already account for the
    # three mandatory closing cells. In front, exclude the opening ”.
    base = 6 if back else 0
    layer = [set() for _ in range(stop+1)]
    layer[base].update(key(0,b'',x) for x in (END if back else '±'))
    seen = set()
    for i in range(base,stop+1):
        for k in layer[i]:
            if k in seen:
                continue
            seen.add(k)
            if not back and k==key(0,b'','∥'):
                assert i==14
            if i==stop:
                continue
            for d,n in adjacent(g,decode(k),back):
                if i+d<=stop and n not in seen:
                    layer[i+d].add(n)
        print('Reverse' if back else 'Opening',i,'states',len(seen),flush=True)
        layer[i].clear()
    if not back:
        assert key(0,b'','∥') in seen
    return seen


def slot(v):
    # A collision can keep an extra candidate, never remove one.
    h = crc32(v.encode('utf-16-le'))
    return h>>8,1<<(h&7)


def target(reverse):
    table = bytearray(1<<24)
    one = set()
    largest = 0
    for z in reverse:
        q = sorted(decode(z)[-1])
        largest = max(largest,len(q))
        one.update(q)
        for n in range(2,len(q)+1):
            for w in combinations(q,n):
                index,mask = slot(''.join(w))
                table[index] |= mask
    print('Reverse scalars',len(one),'largest queue',largest,flush=True)

    def possible(q,budget):
        needed = sum(map(charge,q))-budget
        if needed<=0:
            return True
        if needed>2*largest:
            return False
        v = sorted(c for c in q if c in one)
        if sum(map(charge,v))<needed:
            return False
        n = (needed+1)//2
        if n==1:
            return True
        for w in combinations(v,n):
            index,mask = slot(''.join(w))
            if table[index]&mask:
                return True
        return False

    return possible


def disjoint(g,reverse,stop):
    possible = target(reverse)
    layer = [set() for _ in range(stop+1)]
    layer[0].add(key(0,b'','‖'))
    assert layer[0].isdisjoint(reverse)
    seen = set()

    @cache
    def moves(a,p,c):
        # Check the invariant using only the changed letters.
        out = set()
        for x,e,m,w,t,r in g.choices(a,p,c):
            change = sum(map(g.inactive,t))-int(bool(c) and g.inactive(c))
            if change!=int(e==20 and bool(r))-int(a==20):
                continue
            assert len(w)==charge(c)
            out.add((e if r else 0,r,t))
        return out

    for i in range(stop):
        for k in layer[i]:
            if k in seen:
                continue
            seen.add(k)
            a,p,q = decode(k)
            for u in ((q,) if p or len(q)<2 else set(turns(q,p))):
                j = i+charge(u[:1])
                if j>stop:
                    continue
                for b,r,t in moves(a,p,u[:1]):
                    v = u[1:]+t
                    if not r and not v:
                        continue
                    if not r and len(v)>1:
                        v = min(turns(v,r))
                    n = key(b,r,v)
                    if n in seen or n in layer[j]:
                        continue
                    # Test the exact key, even at the cut and before filtering.
                    assert n not in reverse,(j,b,r,v)
                    if j<stop and possible(v,stop-j):
                        layer[j].add(n)
        print('Forward expanded from',i,'retained',len(seen),flush=True)
        layer[i].clear()
    return len(seen)


def verify():
    data = labels()
    boundaries(*data)
    g = Graph(*data)
    audit(g)
    assert len(layers(g,False,14))==3844
    reverse = layers(g,True,43)
    assert len(reverse)==471772
    g.suffix.cache_clear()
    assert disjoint(g,reverse,33)==313295
    print('Disjoint through 75 suffix bytes. Minimum raw length',len(FIRST[-1])+14+len(MARK[-1])+76)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
