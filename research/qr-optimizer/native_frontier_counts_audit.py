"""Inverse price enumeration for the unrestricted QR Pareto relaxation."""
from csv import DictReader
from functools import cache
from hashlib import sha256
from pathlib import Path

import optimize
from optimize import capacity

DATA = Path(optimize.__file__).resolve().parent/'out/native-frontier.csv'


def proposals():
    """Every strict one-step improvement, including the final price of each row."""
    with DATA.open(encoding='ascii') as f:
        for row in DictReader(f):
            level = row['level']
            v,u,n,end = (int(row[key]) for key in ('aligned_version','minimum_version',
                                                    'minimum_cells','last_cells'))
            prices = list(map(int,row['prices_by_limit'].split()))
            assert len(prices)==end-n+1 and prices==sorted(prices,reverse=True)
            yield level,v,u,n-1,capacity(u,level),False,'length'
            for limit,price in enumerate(prices,n):
                yield level,v,u,limit,price-1,price==prices[-1],'price'


def possible(n,r,k,z,m,wide):
    """Recover competing segments s, unchanged pages h and extra Kanji splits a."""
    p = 13*n
    # The two endpoints of the shift force two Hanzi segments.
    hanzi = max(2,k-1)
    # E >= 42113, h >= 1 and e >= 31, with e=s-h. The upper
    # limits on s use both j<=s-2 and j<=k+n-r in m=p+18s-4j+12e.
    lo = max(32,k+hanzi,(42113+11*z-27*m+53)//54,(m-p+4*k+12+29)//30)
    hi = min(n,(m-p-380)//14,(m-p+4*(k+n-r)-372)//18)
    if wide is not None:
        hi = min(hi,(wide-m)//2)
    # Each fixed m selects just one parity of s.
    for s in range(lo+(lo-(m-p)//2)%2,hi+1,2):
        g,rem = divmod(p+30*s-4*k-m,4)
        assert not rem
        h = min(2*k,s-31,g//3)
        a = g-3*h
        if h>=1 and a<=min(n-r,s-k-hanzi):
            assert 0<=a and p+18*s-4*(k+a)+12*(s-h)==m
            return True
    return False


@cache
def inverse(level,v,u,limit,budget):
    """Maximize B via prices z and m, with no call to the forward arithmetic."""
    x = capacity(v-1,level)+1
    assert limit<=887  # integrality eliminates the 5n/4440 correction
    answer = -1
    for n in range(limit,66,-1):
        # A shorter length cannot improve these upper bounds.
        if 45*n-276<x or (25+2*(v>27))*n+budget-x<=answer:
            break
        p = 13*n
        w = None if u<=26 else budget-(budget-n)%4
        high = budget if w is None else min(w-64,(15*w+p)//16)
        high -= (high-n)%2
        smax = min(n,(high-p-380)//14)
        if high<2200 or smax<32:
            continue
        # Wide aligned price z is n modulo four. D and E give ceilings.
        zmax = min(45*n-276,(5*high-7482)//2,(27*(high+2*smax)-42113)//11)
        if w is not None:
            zmax = min(zmax,(27*w-42113)//11)
        for z in range(x+(n-x)%4,zmax+1,4):
            # 1<=k<=(r+1)/2, A>=63663 and the overhead bound.
            lo = max(3,(z-p+4+31)//32,(63663-43*high+18*z+35)//36)
            lo = max(lo,(z+270-43*n+1)//2)
            hi = min(n-2,(z-p+2)//30,(high+8*z-1373)//373)
            hi = min(hi,(2*high-2946-41*n+5*z)//220)
            if v<=27:
                hi = min(hi,(z-x)//2)
            # When z increases by four, hi can increase by at most two.
            if 25*n+high-z+2*hi<=answer:
                break
            for r in range(hi,lo-1,-1):
                k = (p+32*r-z)//4
                aligned = z-2*r
                if 25*n+high-aligned<=answer:
                    break
                # Enumerate actual middle price m, even when the competing
                # target is wide. A fixed (n,z,r,m) fixes the objective.
                low = max(2200,373*r+1373-8*z,(63663+18*aligned+42)//43,
                          (7482+2*z+4)//5,p+14*k+18*max(2,k-1)+372,
                          answer+1-25*n+aligned,1473-25*n+aligned+14*k)
                for m in range(high,low-1,-2):
                    if possible(n,r,k,z,m,w):
                        answer = 25*n+m-aligned
                        break
    return answer


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    results = {'length':[],'price':[]}
    digest = sha256()
    for e,v,u,n,y,known,kind in proposals():
        value = inverse(e,v,u,n,y)
        assert not known or value==-1
        results[kind].append(value)
        digest.update(f'{value}\n'.encode('ascii'))
    for kind,values in results.items():
        print(kind,'checks',len(values),'largest B',max(values),
              'exact',sum(t<0 for t in values),'with proved B cutoff 2150',sum(t<2150 for t in values))
    print('Proposal scores SHA256',digest.hexdigest())
    assert digest.hexdigest()=='a08460629451cba29c8d801fcf9e6f4bd1548c4c6c75193bad19d724af3597c6'


if __name__=='__main__':
    verify()
