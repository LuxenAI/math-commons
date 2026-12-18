"""Independent price and direction checks on the unrestricted proof."""
from collections import Counter, defaultdict
from functools import cache
from itertools import product

from native_queue_bound import START, combine, join, prepare, weights
from native_limit import pages, table

if not __debug__:
    raise RuntimeError('Enable assertions')


V,L=weights()
assert V[0]==0 and pages(13,b'\xa1\xb1')==(29,30)


def val(x,y):return 10000*(463*y-143*x)


@cache
def exact(row):
    # Deliberately minimize over all ways to assign the dual Hanzi cells.
    def count(pages,wide):
        x=0
        for i,((_,b),e) in enumerate(zip(row,pages)):
            x+=13
            if not i or e!=pages[i-1]:x+=12
            if not i or e!=pages[i-1] or (b==20)!=(row[i-1][1]==20):
                x+=14+4*(b!=20)+2*wide
        return x
    options=[(29,30) if b==31 else (b,) for e,b in row]
    return val(min(count(p,1) for p in product(*options)),count([e for e,b in row],0))


@cache
def label(row):
    u=None
    cost=0
    for k in row:
        u,w=combine(u,k)
        cost+=w
    assert cost==exact(row)
    return u


tested=0
for row in product(tuple(product((15,26),(20,29,30,31))), repeat=5):
    for i in range(1,5):
        a,b=row[:i],row[i:]
        assert exact(a)+exact(b)-join(label(a),label(b[::-1]))==exact(row)
        tested+=1
print('Dual boundaries and exact prices', tested)


@cache
def h(k):
    return min(x-join(u,k) for u,x in L.items())


local=list(table())
edges,initial=prepare(local)
assert initial==min(L.values())
assert sum(V[c] for c in START[1])+L[START[2]]==exact(((15,31),))
# Check one full set of input and output residuals in both directions.
# For reverse, require a predecessor with only a consumed head or empty.
last=(26,31)
for rev in (False,True):
    expected=defaultdict(list)
    for p,c,r,t,e,m,w in local:
        a=((c,) if c else ())
        b=tuple(i for i in (t&65535,t>>16) if i)
        j=pages(m,w)
        k=(e,31 if len(j)==2 else j[0])
        u=(p,a,last)
        v=(r,b,label((last,k)))
        d=V[-r]+sum(V[x] for x in b)-V[-p]-V[c]
        w=exact((last,k))-exact((last,))-d+3
        if rev:
            assert exact((k,last))==exact((last,k))
            expected[r,b,last].append(((p,a,v[2]),w+h(v[2])-h(last)))
        else:
            expected[u].append((v,w+L[last]-L[v[2]]))
    for key,row in expected.items():
        got=Counter((u,w) for u,w in edges(key,rev) if not rev or len(u[1])<=1)
        assert got==Counter(row)
    print('Reverse' if rev else 'Forward',len(expected),'residuals',len(local),'rules')
