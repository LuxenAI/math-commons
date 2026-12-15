"""Exact 881-bit price for a forward shared Hanzi to C exit at d<=2."""
from collections import defaultdict, deque
from itertools import chain
from math import inf

from larger import TMP, tables
from mappings import alphabet, units, HANZI, SHARED
from optimize import HEADER
from pair_l import catalogue
from round_price import arcs, passes

TARGETS = (bytes.fromhex('a4a1a1a1b1'),bytes.fromhex('a4a1aea1b1'))


def remaining(c,wrap):
    """Accept the split-dot language except for the two target queues."""
    assert wrap
    # Track the first five bytes. Move to the usual automaton on a
    # mismatch. Only a premature match of the full targets is suppressed.
    for i,j in arcs(c,True):
        if i!=0:
            yield i,j
        for pos,state in enumerate((0,1,3,1,3,1)):
            if state!=i:
                continue
            src=0 if pos==0 else pos+6
            if pos==5 or c not in {q[pos] for q in TARGETS} or (j==6 and pos!=4):
                yield src,j
            elif j!=6:
                yield src,pos+7


def check_language():
    """Compare automata over all words via their reachable state sets."""
    letters=[0,*range(128,256)]
    def transition(edges):
        by=defaultdict(set)
        for c in letters:
            for i,j in edges(c,True):
                by[i,c].add(j)
        def advance(states,c):
            return frozenset(j for i in states for j in by[i,c])
        return advance
    original,other=transition(arcs),transition(remaining)
    start=frozenset([0])
    todo=deque([(start,start,b'')])
    prefixes={q[:k] for q in TARGETS for k in range(len(q)+1)}
    seen=set()
    while todo:
        before,after,prefix=todo.popleft()
        state=before,after,prefix
        if state in seen:
            continue
        seen.add(state)
        assert (6 in after)==(6 in before and prefix not in TARGETS)
        if prefix in TARGETS:
            assert 6 in before
        for c in letters:
            p=None if prefix is None else prefix+bytes([c])
            todo.append((original(before,c),other(after,c),p if p in prefixes else None))
    assert set(TARGETS)<=set(p for _,_,p in seen)
    print('Queue-language comparison',len(seen),'reachable states')


def zero(c):
    data=units(c)
    return {x for x in data.values() if len(x)==1 or (
            len(x)==2 and x in (data.get(20),HANZI.get(c)))}


def seeds(target,free=False):
    # Run S backward from each possible C entry, through the dot.
    assert target in TARGETS
    assert SHARED['·']==b'\xa1\xa4' and zero('·')=={b'\xb7'}
    assert target[-2:]==SHARED['”']
    assert {c for c,w in SHARED.items() if w==target[-2:]}=={'”'}
    assert {x for x in zero('”') if x.endswith(b'\xa1')}=={b'\xa1'}
    first,=[c for c,w in SHARED.items() if w==target[1:3]]
    if free:
        assert all(len(x)<=2 and x[-1]!=0xa1 for x in units('·').values())
        assert {x for x in units('”').values() if x.endswith(b'\xa1')}=={b'\xa1'}
        return {x+y for x in units('·').values() for y in units(first).values()}
    return {b'\xb7'+x for x in zero(first)}


def choices(c):
    data=units(c)
    for e,y in data.items():
        yield e,4,y
    if len(data.get(20,b''))==2:
        yield 20,8,data[20]
    if c in HANZI:
        yield 29,13,HANZI[c]
    if c in SHARED:
        yield 30,13,SHARED[c]


def prefix_rules(free):
    exact,overlap,initial=defaultdict(set),defaultdict(set),defaultdict(set)
    for c,words in alphabet():
        if c.isascii():
            assert words=={c.encode()}
            continue
        for x in (words if free else zero(c)):
            assert x in words
            for page,mode,y in choices(c):
                edge=x,page,mode,y
                assert 1<=len(y)<=3
                assert (8*len(y) if mode==4 else 13)>=12*(len(y)-len(x))
                exact[y].add(edge)
                for k in range(1,len(y)):
                    if x.endswith(y[:k]):
                        overlap[y[k:]].add(edge)
                if len(y)>len(x) and y.startswith(x):
                    initial[y[len(x):]].add(edge)
                if len(y)==3 and len(x)==1 and y[1:2]==x:
                    initial[y[-1:]].add(edge)
    return tuple({k:sorted(v) for k,v in t.items()} for t in (exact,overlap,initial))


def prefix(table,roots,cap,band):
    """Allow free ASCII rotations and both aligned and crossing starts."""
    exact,overlap,initial=table
    def step(e,m,a,b,y):
        return (8*len(y) if b==4 else 13)+12*(e!=a)+HEADER[b][band]*((e,m)!=(a,b))
    todo=[(q,30,13,0) for q in sorted(roots)]
    best={}
    checks=0
    while todo:
        q,e,m,cost=todo.pop()
        key=q,e,m
        if cost+12*len(q)>cap or cost>=best.get(key,cap+1):
            continue
        best[key]=cost
        if q[-1]<128:
            todo.append((q[-1:]+q[:-1],e,m,cost))
        # Non-catalogue identities can only be UTF-8. A shorter q
        # would imply a proper prefix/suffix overlap of a UTF-8 scalar.
        for k in range(2,min(len(q),4)+1):
            w=q[-k:]
            try:
                c=w.decode('utf8')
            except UnicodeError:
                continue
            if len(c)==1:
                todo.append((w+q[:-k],26,4,cost+step(e,m,26,4,w)))
        for x,a,b,y in initial.get(q,()):
            if cost+step(e,m,a,b,y)<=cap:
                return True
        rows=chain(overlap.get(q,()),*(exact.get(q[-k:],())
                                      for k in range(1,min(len(q),3)+1)))
        for x,a,b,y in rows:
            checks+=1
            t=cost+step(e,m,a,b,y)
            n=len(q)+len(x)-len(y)
            if n<=0 or t+12*n>cap:
                continue
            r=(x+q)[:n]
            assert r+y==x+q
            todo.append((r,a,b,t))
    print('Excluded prefix through',cap,'band',band,'roots',len(roots),len(best),'states',checks,'steps')
    return False


def verify():
    check_language()
    TMP.mkdir(exist_ok=True)
    path=TMP/'direct-transitions.txt'
    tables(path)
    _,pages=catalogue(path)
    # round_price.inspect proves all other pages spend at least four d.
    assert passes(pages[22],False,104,2)==inf
    assert passes(pages[22],True,104,2,edges_for=remaining,states=12)==inf
    print('Only two possible queues through 104 non-ASCII C words')
    assert seeds(TARGETS[0])==set(map(bytes.fromhex,('b7a1a1','b78140')))
    assert seeds(TARGETS[1])==set(map(bytes.fromhex,('b7a1','b791','b78165','b7a1ae')))
    table=prefix_rules(False)
    assert not prefix(table,seeds(TARGETS[0]),146,0)
    assert prefix(table,seeds(TARGETS[0]),147,0)
    del table
    table=prefix_rules(True)
    roots=seeds(TARGETS[0],True)|seeds(TARGETS[1],True)
    assert len(roots)==30
    for band,price in enumerate((94,104,106)):
        assert not prefix(table,roots,price-1,band)
        assert prefix(table,roots,price,band)
        floor=price+24+HEADER[13][band]+3*13+HEADER[4][band]+87*8
        assert floor==(881,901,905)[band]
        print('Full price at least',floor,'in band',band,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
