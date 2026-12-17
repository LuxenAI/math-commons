"""Cross-check UTF-8 length floors using scalar prices and all segment boundaries."""
from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import chain

from qrcode import base,constants
from mappings import clean, PLAIN, units

# Numeric and Alphanumeric pack in groups of 3 and 2 respectively.
STEP = {1:(4,3,3),2:(6,5),4:(8,),8:(13,),13:(13,)}
HEAD = {1:(14,16,18),2:(13,15,17),4:(12,20,20),8:(12,14,16),13:(16,18,20)}
INF = 10**9


def catalogue():
    # The shortest word is sufficient for a mode with no count or decoder constraints.
    byte = defaultdict(set)
    cells = {8:set(),13:set()}
    for n in range(65536):
        c = chr(n)
        if not clean(c) or c in '\ufeff\ufffd':
            continue
        u = len(c.encode())
        spelling = units(c)
        for e,w in spelling.items():
            byte[e].add((u,len(w)))
        if len(spelling.get(20,b''))==2:
            cells[8].add(u)
        if c in PLAIN:
            cells[13].add(u)
    # Outside the BMP the model has only UTF-8.
    byte[26].add((4,4))
    assert byte[3]=={(1,1),(2,1)}
    assert byte[20]=={(1,1),(3,1),(2,2),(3,2)}
    assert byte[26]=={(j,j) for j in range(1,5)}
    assert cells=={8:{2,3},13:{2,3}}
    # Grant every explicit ECI route any spellings it wants at the price
    # of one declaration. This includes implicit prefixes before that ECI.
    byte[0] = set(chain.from_iterable(byte.values()))
    assert byte[0]=={(1,1),(2,1),(3,1),(2,2),(3,2),(3,3),(4,4)}
    for e in (3,20,26,0):
        options = [(1,1,1),(2,1,1)]
        options += [(mode,u,1) for mode,sizes in cells.items() for u in sizes]
        options += [(4,u,n) for u,n in sorted(byte[e])]
        yield e,options


def prices(options,b,opening,N):
    # Each state is an open segment with its packed phase. Start a fresh
    # segment at any prior boundary or continue the open one.
    rows = [{} for _ in range(N+1)]
    rows[0][0,0] = opening
    for u,row in enumerate(rows[:-1]):
        for (last,phase),d in row.items():
            for m,span,count in options:
                if u+span>N:
                    continue
                dest = rows[u+span]
                steps = STEP[m]
                cost = d+HEAD[m][b]+steps[0]*count
                key = m,1%len(steps)
                if cost<dest.get(key,INF):
                    dest[key] = cost
                if m==last:
                    cost = d+steps[phase]*count
                    key = m,(phase+1)%len(steps)
                    if cost<dest.get(key,INF):
                        dest[key] = cost
    return tuple(min(row.values()) for row in rows)


@cache
def bits(v,e):
    ec = getattr(constants,'ERROR_CORRECT_'+e)
    return 8*sum(block.data_count for block in base.rs_blocks(v,ec))


def band(v):
    return (v>9)+(v>26)


def size(v,e):
    return (bits(v,e)-HEAD[4][band(v)])//8 if v else 0


def verify():
    N = 3*size(40,'L')+1
    modes = list(catalogue())
    low = []
    for band_index,h in enumerate(HEAD[4]):
        results = {e:prices(options,band_index,12 if e==0 else 0,N) for e,options in modes}
        floor = list(map(min,zip(*results.values(),strict=True)))
        for u in range(1,N+1):
            formula = min(HEAD[1][band_index]+(10*u+2)//3,
                          h+8*((u+1)//2),h+8*(u//3+u%3))
            assert floor[u]==formula
        print('Band',band_index,'lengths checked',N)
        low.append(floor)
    for level in 'LMQH':
        versions = range(1,41)
        holes = {}
        dest = [None]*(N+1)
        for v in versions:
            m = size(v,level)
            cap = bits(v,level)
            fit = [u for u in range(1,N+1) if low[band(v)][u]<=cap]
            holes[v] = sorted(set(range(1,3*m+1))-set(fit))
            assert max(fit)==3*m and holes[v]==[3*m-1]
            for u in fit:
                if dest[u] is None:
                    dest[u] = v
        candidates = []
        for u in range(1,N+1):
            if dest[u] is None:
                continue
            # If raw UTF-8 fits in one Byte segment, the old version is
            # no greater. Beyond that range assume any source through 40.
            a = next((v for v in versions if size(v,level)>=u),40)
            b = dest[u]
            saved = 1-Fraction(17+4*b,17+4*a)**2
            candidates.append((saved,a,b,u))
        gain = max(candidates)[0]
        opt = [(a,b,u) for z,a,b,u in candidates if z==gain]
        print(level,'40 holes checked, max saved',gain,'source destination U',opt)
        print(level,'largest version gain',max(a-b for z,a,b,u in candidates))
        for a in versions:
            b = min(d for _,v,d,_ in candidates if v==a)
            u = 3*(size(a-1,level)//3+1)
            assert size(a-1,level)<u<=size(a,level)
            assert dest[u]==b
            assert low[band(b)][u]<=bits(b,level)
            assert HEAD[4][band(b)]+8*(u//3)<=bits(b,level)
    print('Every source minimum attainable by repeated halfwidth KA.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
