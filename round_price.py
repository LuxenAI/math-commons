"""Synchronized reverse passes through a single-byte QR suffix. See ROUND_PRICE.md."""
from collections import defaultdict
from math import inf

from larger import TMP, tables
from mappings import SHARED
from pair_l import catalogue, checked_distances, predecessors

WORDS = set(SHARED.values())
LEADS = sorted({word[0] for word in WORDS})
N = 7
assert LEADS == [0xa1,0xa3,0xf5]


def arcs(c,wrap):
    """Read a queue at entry to C. Byte 0 represents any ASCII byte."""
    if wrap:
        if c==0xa4:
            yield 0,1
        rest=1
    else:
        yield 0,0
        if c==0xa1:
            yield 0,1
        if c==0xa4:
            yield 1,2
        rest=2
    if c<128:
        yield rest,rest
    for i,b in enumerate(LEADS,3):
        if c==b:
            yield rest,i
        if bytes((b,c)) in WORDS:
            yield i,rest
            if wrap and c in (0xa1,0xae,0xb1,0xc1):
                yield i,6


def charge(c):
    """Lower bits per C scalar, allowing a free Alphanumeric header."""
    return 5 if 65<=c<=90 else 8


def passes(rules,wrap,limit,budget,*,ascii_cost=0,edges_for=arcs,states=N,trace=None,terminal83=False,terminal82=False):
    """Least C count up to limit for the specified queue language and d cap.

    budget=None ignores d. Matrices store endpoints, d and minimum cost.
    The left copy of the automaton reads untouched letters of a pass.
    The right copy reads their replacements. One zero-cost jump from
    accept to start separates the two parts at a letter boundary.
    """
    # In trace mode, work in bits, preserving every possible low byte.
    # Retain all heights for reconstruction of non-minimal paths as well.
    weighted=trace is not None
    if weighted:
        assert not ascii_cost
    def weight(c):
        return charge(c) if weighted else (1 if c>=128 else ascii_cost)
    terminal=weight(128)
    accept=6 if wrap else 2
    choices=set()
    roots=set()
    for x,y,d in rules:
        y=y[0]
        assert len(x)<=3 and y>=128 and max(x)>=128
        if budget is None:
            d=0
        if len(x)>1 and x.endswith(bytes([y])):
            assert len(x)==2
            assert x[0]>=128
            roots.add((x[0],d))
        assert min(x)>=64
        choices.add((x if weighted else bytes(b if b>=128 else 0 for b in x),y,d))
    for c in (range(64,128) if weighted else (0,)):
        choices.add((bytes([c]),c,0))
    if terminal82:
        # The reverse Hanzi terminal consumes the remaining 82 at a
        # cost of two d. The result counts this one word along with C.
        assert not wrap and not weighted and not terminal83
        roots={(0x82,0 if budget is None else 2)}
    if terminal83:
        # Reverse unmarked Latin-1 ends with C3 in the expanded
        # stream against 83 C3 in the base. No earlier U can move.
        assert not wrap and not weighted
        roots={(0x83,0 if budget is None else 1)}
    if budget is None:
        budget=0
    if not roots or min(d for _,d in roots)>budget:
        return inf
    cap=budget-min(d for _,d in roots)
    moves=[(x,y,d) for x,y,d in choices if d<=cap]
    if weighted:
        trace.update(moves=moves,roots=roots,history=[])
    def store(m,i,j,d,k):
        if d<=cap and k+terminal<=limit and k<m[i].get((j,d),limit):
            m[i][j,d]=k

    def product(a,b):
        out=defaultdict(dict)
        for i,row in a.items():
            for (j,d),k in row.items():
                for (l,e),v in b.get(j,{}).items():
                    store(out,i,l,d+e,k+v)
        return out

    def fee(i,j,c):
        # A low byte after the dot was appended by an ASCII rotation in S.
        return ascii_cost if c==0 and i==j==(1 if wrap else 2) else 0

    def blank():
        return defaultdict(lambda:defaultdict(dict))

    # At height zero a whole letter is untouched, or rewritten exactly once.
    a=blank()
    for c in range(256):
        for i,j in edges_for(c,wrap):
            store(a[c],i,j,0,fee(i,j,c))
            if j==accept:
                store(a[c],i,states,0,fee(i,j,c))
    for x,y,d in moves:
        edges=[(i,j,fee(i,j,x[0])) for i,j in edges_for(x[0],wrap)]
        for c in x[1:]:
            edges=[(i,v,z+fee(u,v,c)) for i,j,z in edges for u,v in edges_for(c,wrap) if u==j]
        for i,j,z in edges:
            store(a[y],i+states,j+states,d,z+weight(y))

    best=inf
    for depth in range(limit//terminal):
        if weighted:
            trace['history'].append(a)
        for r,initial in roots:
            for i,row in a[r].items():
                for (j,d),k in row.items():
                    if j==i+states and d+initial<=budget:
                        best=min(best,k+terminal)
        if depth+2>limit//terminal or (not weighted and depth+2>=best):
            break
        b=blank()
        for x,y,price in moves:
            m=a[x[0]]
            for c in x[1:]:
                m=product(m,a[c])
            for i,row in m.items():
                for (j,d),k in row.items():
                    store(b[y],i,j,price+d,k+weight(y))
        a=b
    return best


def inspect(shared,pages):
    fees=predecessors(shared)
    relevant={}
    for page,rules in pages.items():
        _,pairs=checked_distances([(x,y[0],d) for x,y,d in rules])
        needed=min(pairs.get((i,0xa4,wrap),inf) for i,wrap in fees)
        if needed<inf:
            relevant[page]=needed
    assert relevant=={7:4,21:7,22:2,23:9}
    print('Minimum d in the pair relaxation',relevant,flush=True)
    for budget,limit,ascii_cost in [(2,87,0),(3,10,0),(3,15,1),(4,10,0),(None,9,0)]:
        for page,needed in relevant.items():
            if budget is not None and needed>budget:
                continue
            answer=tuple(passes(pages[page],w,limit,budget,ascii_cost=ascii_cost)
                         for w in (False,True))
            expected=(inf,inf)
            if page==22:
                expected=(inf,87) if budget==2 else (limit,inf)
            assert answer==expected,(page,budget,answer,expected)
            print('Page',page,'d cap',budget,'ASCII cost',ascii_cost,
                  'through',limit,'intact and split',answer,flush=True)


def verify():
    TMP.mkdir(exist_ok=True)
    path=TMP/'round-transitions.txt'
    tables(path)
    inspect(*catalogue(path))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
