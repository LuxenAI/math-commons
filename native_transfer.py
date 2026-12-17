"""Transfer middle-width coverage to starting versions 28–40 by integer prices."""
from csv import DictReader
from pathlib import Path

from optimize import capacity

PRICES = Path(__file__).resolve().parent/'out/native-cut/prices.csv'


def middle(x,y,one=False,overhead=0):
    """Upper bounds on 5Y−2X and 43Y−18Xmid for a strict improvement.

    x is a lower bound on Xwide, or its exact value when one is set.
    y is an upper bound on Ymid. A positive overhead requires an
    independently checked lower bound on T for each complete shift.
    """
    first = second = -10**9
    for b in (y,y-1):
        start = x+(b-x)%2
        if one and x!=start:
            continue
        first = max(first,5*b-2*start)
        for u in ([start] if one else [start,start+2]):
            r,slack = divmod(b+8*u-6,373)
            # At this maximal r there is at most one possible a = n−r.
            a = (u-r)%4
            n = r+a
            k = (45*r+13*a-u)//4
            assert u==45*r+13*a-4*k and (b-13*n-14*k)%2==0
            if slack<117*a or (b-13*n-14*k)//2%3>a:
                r -= 1
            if overhead:
                r = min(r,(b+8*u-18-overhead)//373)
            second = max(second,43*b-18*u+36*r)
    return first,second


def wide(x,y):
    """Maximize 27W−11X using X and W congruent modulo four."""
    return max(27*b-11*(x+(b-x)%4) for b in range(y-3,y+1))


def grid(rows,versions=False,overhead=0):
    result = {}
    for row in rows:
        e = row['level']
        v,u,p,one = (int(row[t]) for t in ('aligned','best','Y','one_bit_required'))
        x = capacity(v-1,e)+1
        assert v>=28 and 10<u<v and 13*((x+44)//45)>capacity(9,e)
        assert capacity(u-1,e)<p<=capacity(u,e)
        y = capacity(u-1,e) if versions else p-1
        d,a = middle(x,min(y,capacity(26,e)),one,overhead)
        f = wide(x,y) if u>27 or (u==27 and not versions) else -10**9
        result[v,e,one] = (d,a,f)
    return result


def verify(overhead=0):
    with PRICES.open(encoding='ascii') as inp:
        rows = list(DictReader(inp))
    p = grid(rows,False,overhead)
    assert len(rows)==len(p)==53
    assert set(p)=={(v,e,0) for v in range(28,41) for e in 'LMQH'}|{(40,'L',1)}
    for versions in (False,True):
        c = grid(rows,versions,overhead)
        for extra in (False,True):
            group = {k:t for k,t in c.items() if bool(k[2])==extra}
            print('Version' if versions else 'Price','exact overflow' if extra else 'regular')
            for j,name in enumerate(('5Y−2X','43Y−18Xmid','27W−11X')):
                top,key = max((v[j],k) for k,v in group.items())
                if top>=0:
                    print(name,'strict cutoff',top+1,'at',key[:2])
    starts = {k:t for k,t in p.items() if not k[2]}
    mid = {k:t for k,t in starts.items() if t[2]<0}
    assert len(mid)==45
    for c in (62823,63663,64000,1+max(t[1] for t in mid.values())):
        keys = sorted(k for k,(d,a,f) in mid.items() if a<c)
        print('If middle coverage reaches',c,'settled',len(keys),'of 45 middle prices')
        if c==63663:
            print(' '.join(str(v)+'-'+e for v,e,_ in keys))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
