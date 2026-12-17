"""Joint necessary prices for the unresolved wide-to-middle comparisons."""
from argparse import ArgumentParser
from csv import DictReader
from typing import NamedTuple

from native_transfer import PRICES, capacity, middle

D_MIN, A_MIN, E_MIN, T_MIN = 7301, 63663, 42113, 1355


class Counts(NamedTuple):
    X: int
    Y: int
    n: int
    r: int
    k: int
    s: int
    j: int
    e: int

    def scores(self):
        X,Y,n,r,k,s,j,e = self
        return 5*Y-2*X, 43*Y-18*(X-2*r), 27*(Y+2*s)-11*X, 25*n+Y-X+2*r


def ceil(a,b):
    return -(-a//b)


def contenders(x,y,one=False):
    """One representative per feasible (X,Y,n,r,k,s), at the exact budget Y=y.

    A candidate must be a single shift over the whole string. The caller
    verifies the isolation test first. These counts only give necessary tests.
    """
    xmax = x if one else (5*y-D_MIN)//2
    for X in range(x+(y-x)%2,xmax+1,2):
        if 5*y-2*X < D_MIN:
            continue
        r_min = max(3,ceil(A_MIN-43*y+18*X,36))
        r_max = (y+8*X-30-T_MIN)//373
        for r in range(r_min,r_max+1):
            # X = 45r + 13a - 4k, a = n-r. At least 31 declarations.
            lo = max(0,ceil(X+4-45*r,13))
            hi = (y+8*X-373*r-18-12*31)//117
            for a in range(lo+(X-r-lo)%4,hi+1,4):
                n = r+a
                k = (45*r+13*a-X)//4
                if 2*k+1 > r:
                    continue
                # h = s-e counts unchanged assignments at mode switches.
                # u = j-k counts extra Kanji splits. Bound 4(u+3h).
                start = max(32,2*k+1,ceil(E_MIN+11*X-27*y,54),ceil(y-13*n+4*k+12,30))
                end = min(n,(y-13*n+4*(k+a)+24*k)//30)
                for s in range(start,end+1):
                    g,rem = divmod(13*n+30*s-4*k-y,4)
                    if rem:
                        continue
                    h = min(2*k,s-31,g//3)
                    u = g-3*h
                    if h>=1 and u<=min(a,s-2*k-1):
                        yield Counts(X,y,n,r,k,s,k+u,s-h)


def cases():
    """Only the 17 high starts and the separate exact overflow need a scan."""
    with PRICES.open(encoding='ascii') as f:
        for row in DictReader(f):
            e = row['level']
            v,best,p,one = (int(row[t]) for t in ('aligned','best','Y','one_bit_required'))
            if best>26:
                continue
            x = capacity(v-1,e)+1
            # At most 45 wide bits per cell. The payload excludes narrow widths.
            assert v>=28 and 13*ceil(x,45)>capacity(9,e)
            _,top = middle(x,p-1,one,T_MIN)
            if top<A_MIN:
                continue
            # The shift leaving lead three cannot afford even one outside cell.
            assert top<A_MIN+25*39
            low = next(y for y in range(ceil(D_MIN+2*x,5),p) if middle(x,y,one,T_MIN)[1]>=A_MIN)
            yield f'{v}-{e}'+('*' if one else ''),x,low,p,bool(one)


def bounds(x,low,p,one=False,gain=0):
    """First possible bits and strict thresholds sufficient for each score."""
    first = p
    d,a,e,b = [-1]*4
    for y in range(low,p):
        for trial in contenders(x,y,one):
            D,A,E,B = trial.scores()
            if B<gain:
                continue
            first = min(first,y)
            d,a,e,b = max(d,D),max(a,A),max(e,E),max(b,B)
    return first,(d+1,a+1,e+1,b+1)


def verify(gain=0):
    rows = list(cases())
    assert len(rows)==18 and sum(t[-1] for t in rows)==1
    if gain:
        print('Conditional on coverage strictly below B',gain)
    print('Start, attained bits, previous floor, new floor, sufficient strict D A E B')
    gaps = []
    for key,x,low,p,one in rows:
        first,cuts = bounds(x,low,p,one,gain)
        print(key,p,low,first,*cuts)
        if not one and first<p:
            gaps.append((key,p-first))
    print('Ordinary prices resolved',160-len(gaps),'of 160')
    print('Remaining gaps',gaps,'sum',sum(gap for _,gap in gaps))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--gain',type=int,default=0,help='hypothetical strict B coverage threshold')
    verify(parser.parse_args().gain)
