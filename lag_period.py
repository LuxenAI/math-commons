"""A sharp ratio for every scalar lag on Hanzi-only cycles. LAG_PERIOD.md."""
from collections import Counter, defaultdict, deque
from fractions import Fraction

from mappings import HANZI, PLAIN, SHARED, units
from optimize import HEADER, offers, solve
from projection import SET
from source_eci import single

DOT = '·'
RING = '⊥￥＄←∩℃'
RINGS = (RING, '↓∨∴□', '∪″', '祛溢')


def graph():
    edges = {(c,e,y) for c,x in PLAIN.items() for e in SET
             if (y := single(e,x)) in PLAIN}
    assert len(PLAIN) == 7117 and len(edges) == 11911
    loops = {(c,29,c) for c in HANZI} | {(c,30,c) for c in SHARED}
    assert {edge for edge in edges if edge[0] == edge[-1]} == loops
    assert set(SHARED)-set(HANZI) == {DOT}
    assert all(units(c).get(29)==x for c,x in HANZI.items())
    rep = {c:c for c in PLAIN}
    closed = set(loops)
    for cycle in RINGS:
        for c,d in zip(cycle,cycle[1:]+cycle[:1]):
            assert c in HANZI and c not in SHARED and rep[c] == c
            rep[c] = cycle[0]
            closed.add((c,28 if d == cycle[0] else 30,d))
    assert max(map(len,RINGS)) == 6
    assert closed <= edges
    # Contract the four named rings. Everything else must be acyclic.
    verts = set(rep.values())
    indegree = Counter()
    adj = defaultdict(list)
    for c,e,y in edges-closed:
        adj[rep[c]].append(rep[y])
        indegree[rep[y]] += 1
    pending = deque(c for c in verts if not indegree[c])
    count = 0
    while pending:
        count += 1
        for y in adj[pending.popleft()]:
            indegree[y] -= 1
            if not indegree[y]:
                pending.append(y)
    assert count == len(verts)
    print('Hanzi vertices',len(PLAIN),'arcs',len(edges),'self arcs',len(loops),
          'contracted vertices',count,'nontrivial rings',RINGS)


def score(q,band):
    if q<1 or band not in range(3):
        raise ValueError
    h = HEADER[13][band]+12
    r = q//2
    singleton = max(0,3*r-q) if not band else 0
    return 6*(13*q+2*h*r-singleton), 6*13*q+2*h*r


def sample(q):
    """A closed period of length 6q for q >= 2. The end glyph doubles for odd q."""
    assert q>=2
    word = ''.join((DOT+c)*(q//2)+c*(q%2) for c in RING)
    pages = tuple(28 if c == RING[-1] else 30 for c in word)
    return word,pages


def uniqueness():
    # Any old spelling must start with a declaration at the marker.
    euro = [t for x,items in offers('€',True).items() if x[:1]==b'\x80' for t in items]
    assert euro and all(e>0 and m==4 for e,m in euro)
    for c in RING+DOT:
        pair = PLAIN[c]
        options = {x:{v for v in opts if v[0]>0} for x,opts in offers(c,True).items()
                   if x.startswith(pair) or pair.startswith(x)}
        assert options == {pair:({(30,13)} if c==DOT else {(29,13),(29,4)})}
    for i in range(3):
        diff = lambda n: HEADER[4][i]+16*n-(HEADER[13][i]+13*n)
        assert diff(1)==(-1,5,3)[i] and diff(2)>0
        h = HEADER[13][i]+12
        assert 13*6*h > 13*h and (not i and 13*3*(2*h-3)>14*h or i)
        assert HEADER[4][i]+8+12 == (32,40,40)[i]


def controls():
    for q in (*range(2,13),27,36):
        word,pages = sample(q)
        raw = b''.join(PLAIN[c] for c in word)
        out = ''.join(single(e,PLAIN[c]) for e,c in zip(pages,word,strict=True))
        assert out == word[q:]+word[:q]
        changes = sum(e!=pages[i-1] for i,e in enumerate(pages))
        assert changes == 2*(q//2)
        for b in range(3):
            x,y = score(q,b)
            assert y == 13*len(word)+changes*(12+HEADER[13][b])
            assert Fraction(x,y) <= Fraction(*score(2,b))
            assert (Fraction(x,y) == Fraction(*score(2,b))) == (q%2==0)
            price = solve('€'+word,b'\x80'+raw,b)
            # These finite controls use a single period. Count widths
            # are algebraic when a physical symbol would not fit.
            assert price and price.bits == x+8+12+HEADER[4][b]
        if q<=5:
            print('Lag',q,'old and shifted by width',[score(q,b) for b in range(3)])
    assert [Fraction(*score(2,b)) for b in range(3)] == [
        Fraction(243,106),Fraction(43,18),Fraction(27,11)]


def verify():
    graph()
    uniqueness()
    controls()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
