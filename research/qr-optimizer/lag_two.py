"""Classify the sharp mixed-mode cycles at lead two. See LAG_TWO.md."""
from collections import defaultdict
from functools import cache
from itertools import product

from lag_period import DOT, RING, score, uniqueness
from mappings import SHARED
from mixed_ratio import cells, classes, height, potential, transitions
from native_ratio import price
from optimize import HEADER


def catalogue(rows):
    # State is an edge on a non-dot orbit. Alternation guarantees that
    # an ordinary Hanzi segment on 29 is always a singleton here.
    choices = defaultdict(list)
    active = set()
    for c,d,e,m,n in rows:
        if c!=d:
            active.add(c)
            active.add(d)
        if m==13:
            q = 30 if c in SHARED else 29
        elif m==8:
            q = 20
        else:
            q = 3 if e==27 else e
        choices[c].append((c,d,e,m,n,q))
    assert DOT not in active
    assert len(choices[DOT])==17
    return choices,active


def alternating(choices,active,i,j):
    X,Y = score(2,i)[0],score(2,j)[1]
    dots = [v[2:] for v in choices[DOT]]

    @cache
    def step(u,v):
        p,m,_,q = u
        e,l,n,k = v
        x = price(l,n)+12*(q!=k)+HEADER[l][i]*((q,m)!=(k,l))
        x -= int(i==0 and k==29 and l==13)
        y = price(l,n)+12*(p!=e)+HEADER[l][j]*((p,m)!=(e,l))
        return X*y-Y*x

    @cache
    def bridge(u,v):
        return min(step(u,t)+step(t,v) for t in dots)

    labels = [u for c in sorted(active) for u in choices[c]]
    index = {u:k for k,u in enumerate(labels)}
    assert len(labels)==len(index)==10061
    links = [(index[u],index[v],bridge(u[2:],v[2:]))
             for u in labels for v in choices[u[1]]]
    assert len(links)==58111
    p = [0]*len(labels)
    for _ in range(len(p)):
        changed = False
        for u,v,w in links:
            if p[v]>p[u]+w:
                p[v] = p[u]+w
                changed = True
        if not changed:
            break
    assert all(p[v]-p[u]<=w for u,v,w in links)
    # Equality can use only zero reduced costs. Remove sources and sinks.
    tight = {(u,v) for u,v,w in links if p[v]-p[u]==w}
    while True:
        live = {a for a,b in tight}&{b for a,b in tight}
        keep = {(a,b) for a,b in tight if a in live and b in live}
        if tight==keep:
            break
        tight = keep
    ring = [(c,d,28 if c==RING[-1] else 30,13,2,29)
            for c,d in zip(RING,RING[1:]+RING[:1])]
    assert {(labels[a],labels[b]) for a,b in tight}==set(zip(ring,ring[1:]+ring[:1]))
    for a,b in tight:
        u,v = labels[a][2:],labels[b][2:]
        options = [t for t in dots if step(u,t)+step(t,v)==bridge(u,v)]
        assert options==[(30,13,2,30)]
    print(i,j,'old',X,'paired',Y,'minimum potential',min(p),'tight edges',len(tight))


def verify(rows=None):
    uniqueness()
    if rows is None:
        rows = cells()
    table = classes(rows,height(rows))
    parts = catalogue(rows)
    print('Dot options',len(parts[0][DOT]),'nontrivial states 10061 transitions 58111')
    for i,j in product(range(3),repeat=2):
        # In both extreme cases of dot occupancy, impose a strictly
        # positive margin of one integer unit on every transition.
        for dots in (True,False):
            types = [r for r in table if (r[3]=='D')==dots]
            states,links = transitions(types,i,j,score(2,i)[0],score(2,j)[1])
            potential(len(states),[(a,b,w-1) for a,b,w in links])
        # When the non-dot orbit is a singleton component, both orbits
        # have only loops. Their exact mode/assignment copy is strict.
        for m in (4,8,13):
            low = 8 if m==4 else 13
            assert score(2,i)[0]*(low+HEADER[m][j]) > score(2,j)[1]*(low+HEADER[m][i])
        alternating(*parts,i,j)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
