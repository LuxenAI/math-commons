"""A local reverse suffix with one unmarked word. See DIRECT31.md."""
from collections import defaultdict
from heapq import heappop, heappush
from math import inf

from mappings import CODECS, SHARED
from nojoin38 import inventory, distances, word, Word
from reverse_shrink import catalogue, DOT
from terminal83 import START, UTF


def reach(rules, shared, cap):
    # Charge d only in the reverse distance. In physical order,
    # minimize the number of C words with a fixed ASCII allowance.
    table = defaultdict(list)
    inv = []
    for a, group in sorted(rules.items()):
        for x, mask, extra in sorted(group):
            y = bytes([a])
            table[a].append(Word(x,y,mask,extra))
            inv.append(Word(x[::-1],y,mask,extra))
    possible = distances(inv, reverse=True, per_word=0)
    best, parent, heap = {}, {}, []
    first = [inf]*3
    terminal = None

    def push(q,v,d,a,n,prev=None,step=None):
        if cap is not None and a>cap:
            return
        key = q,v,d,0 if cap is None else a
        if (n,a)>=best.get(key,(inf,inf)):
            return
        best[key] = n,a
        parent[key] = prev,step
        heappush(heap,(n,a,key))

    def price(q,v,n,a):
        # Before the dot the pair remains intact. Earlier shared
        # words must use up a prefix of q without touching the pair.
        if q[0]<128:
            if cap is None or a<cap:
                tail = price(q[1:]+q[:1],v,n,a+1)
                if tail:
                    return [Word(q[:1],q[:1],0,0)]+tail
            return None
        for r in shared.get(q[:2],()):
            if r.y==DOT:
                first[1] = min(first[1],n)
            if v&r.v:
                continue
            if r.y==DOT:
                return [r]
            if DOT in q[2:]:
                tail = price(q[2:]+r.x,r.v,n,a)
                if tail:
                    return [r]+tail

    push(*START,0,0)
    while heap:
        n,a,key = heappop(heap)
        if best[key]!=(n,a):
            continue
        q,v,d,_ = key
        if DOT in q:
            assert d==3
            first[0] = min(first[0],n)
            end = price(q,v,n,a)
            if end and n<first[2]:
                first[2] = n
                terminal = key,end
        if q[0]<128:
            push(q[1:]+q[:1],v,d,a+1,n,key,Word(q[:1],q[:1],0,0))
        for r in table[q[0]]:
            if v&r.v or d+r.d>3:
                continue
            z = q[1:]+r.x
            if possible(z[::-1],3-d-r.d,0):
                push(z,r.v,d+r.d,a,n+1,key,r)
    path = []
    if terminal:
        key,end = terminal
        while parent[key][0] is not None:
            key,r = parent[key]
            path.append(r)
        path = path[::-1]+end
    return len(best),first,path


def witness(path, expected):
    # Decode independently from the actual bytes and check every mask.
    base = bytes.fromhex('c383')
    expanded = bytes.fromhex('c3')
    assert word('Ã',base,expanded)==Word(base,expanded,UTF,1)
    q,v,d = START
    m = a = 0
    assert path[-1].y==DOT and all(len(r.y)==1 for r in path[:-1])
    for r in path:
        if r.v:
            c = r.y.decode(CODECS[22]) if len(r.y)==1 else '·'
            assert r==word(c,r.x,r.y) and not v&r.v
            assert len(r.y)==1 or SHARED[c]==r.y
            v = r.v
            m+=len(r.y)==1
        else:
            assert r.x==r.y==b'c'
            a+=1
        z = q+r.x
        assert z.startswith(r.y) and len(z)>len(r.y)
        q = z[len(r.y):]
        d+=r.d
        base+=r.x
        expanded+=r.y
    assert base==expanded+q and (m,a,d)==expected
    print('Witness m a d',m,a,d,'lead',q.hex())
    print('Expanded',expanded.hex())
    print('Strict c383',' '.join(r.x.hex() for r in path))


def verify():
    seed,pages = catalogue()
    assert seed==(0xa4,0xa1,False)
    shared,_ = inventory()
    assert len(pages)==19
    for p,rules in pages.items():
        if p!=22:
            assert reach(rules,shared,None)==(1,[inf]*3,[])
    print('Only assignment 22 can continue')
    for cap,size,expected in ((None,4993,[14,16,16]),(0,3312,[27,29,31]),
                              (3,5264,[14,29,31]),(4,5344,[14,16,16])):
        n,first,path = reach(pages[22],shared,cap)
        assert (n,first)==(size,expected)
        print('Rotation cap',cap,'states',n,'first pair, aligned, legal',*first)
        witness(path,(31,0,3) if first[2]==31 else (16,4,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
