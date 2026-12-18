"""Rounded version-10 lower bounds. See REPRICE.md."""
from collections import Counter, defaultdict

from narrow_l import FLOOR, labels, profiles, traverse, undominated
from neutral_l import candidates
from optimize import capacity, certify, solve
from widths import FLOORS as PREVIOUS, width

PRICES = {'L':FLOOR, **PREVIOUS}
FLOORS = {level:y+1 for level,y in PRICES.items()}


def rounded(n,eligible,g,x,alpha5=0):
    """Upper bound on 4x−3Z where X ≥ x. See REPRICE.md for conditions."""
    return 8*n+15*eligible-4*((g-x)%3)+3*alpha5


def controls():
    # A neutral run may occur before, between or after the two fixed words.
    cases = ['', '0', '01', '123', 'AB', 'A1A', 'ABCD', *('7'*i for i in range(4,21))]
    checked = 0
    for run in cases:
        for k in range(3):
            text = '駅ط'[:k]+run+'駅ط'[k:]
            raw = b'\x89w\xd8'
            pos = (0,2,3)[k]
            raw = raw[:pos]+run.encode()+raw[pos:]
            x,z = (solve(text,raw,w,False).bits for w in (0,1))
            g = 8*len(raw)+48
            for bound in range(x-2,x+1):
                rhs = rounded(len(raw),1,g,bound)
                assert 4*bound-3*z <= rhs
                if not run:
                    assert 4*bound-3*z == rhs
                checked += 1
    # Omitting the correction for a five-letter Alphanumeric run fails.
    text,raw = 'ABCDE駅ط', b'ABCDE\x89w\xd8'
    x,z = (solve(text,raw,w,False).bits for w in (0,1))
    assert (x,z)==(110,122)
    assert rounded(8,1,112,x)==71 < 4*x-3*z==74==rounded(8,1,112,x,1)
    for expanded in (False,True):
        _,plan,_ = certify(text,raw,'H',expanded)
        assert plan.bits<=x
    print('Rounded inequalities',checked,'Five-letter correction',4*x-3*z-71)


def rows(level,y):
    # Include all neutral candidates at this price. At most one
    # segment can occur, accounting for every ASCII scalar.
    for v,mode,a,j,h,t,u,d,p,b in candidates(level,y):
        if v == y:
            g = 8*(2*h+b+t+a)+24*(h+b-u)
            spare = 50*j+24*h+174*t+264*u+90*d-5642
            assert p == 8*(2*h+b+t+a)+15*(h+t-d)+5*a
            yield j,h,t,u,d,b,g,spare,a,mode
    for v,j,h,t,u,d,b,g,f,a in profiles(level,y+1):
        if v == y:
            yield j,h,t,u,d,b,g,f-5642-234*a,a,0


def arithmetic(level,price=None):
    y = PRICES[level] if price is None else price
    x,z = capacity(9,level)+1, capacity(10,level)
    # The implicit proof bounds 4Y minus the actual greedy price,
    # which is a multiple of eight. This rounding matters at 641.
    assert 4*y-8*((x+7)//8)<(704 if price is None else 720) and 8*y<5*x
    counts = [Counter(),Counter()]
    for j,h,t,u,d,b,g,s,a,mode in rows(level,y):
        c = counts[int(bool(mode))]
        c['total'] += 1
        r,n,eligible = h+b-u,2*h+b+t+a,h+t-d
        assert g == 8*n+24*r
        if width(r,eligible)>z-x:
            continue
        c['width'] += 1
        assert 8*n+16*(h+b+a)<x
        assert a<=4 or mode==1
        if rounded(n,eligible,g,x)<4*x-3*z:
            continue
        c['left'] += 1
        if price is None:
            assert 0<=s<792 and b>t
        else:
            assert 0<=s<936
        yield j,h,t,u,d,b,g,s,a,mode
    expected = {
        'L':(1155,1112,998,314,71,2), 'M':(1246,1106,992,240,63,0),
        'Q':(1245,1113,971,118,22,0), 'H':(1144,766,763,55,3,0),
    }
    if price is None:
        assert tuple(c[k] for c in counts for k in ('total','width','left'))==expected[level]
    print(level,'Byte/native and neutral counts',*[dict(c) for c in counts],flush=True)


def cases(level):
    x = capacity(9,level)+1
    groups = defaultdict(set)
    tests = set()
    for j,h,t,u,d,b,g,s,a,mode in arithmetic(level):
        # At J=88 with zero d, a forced C is impossible at either
        # retained price when all Byte words are non-ASCII. See REPRICE.md.
        if j==88 and not a and not d and t+u>10 and b>2*t+u+5:
            assert (level,h,t,u,b)==('Q',2,11,0,28)
            continue
        k = (g-x)//3+u+a
        if s>=600 and j>=88:
            assert not a
            groups[0].add((j-12,h,max(1,h-(s-600)//24),b,t,u,d,k,a))
        if mode:
            assert level=='L' and (j,h,b+t,a,mode)==(84,23,30,1,1)
        if j in (84,96) or (j in (76,88,100) and not t):
            continue
        needs_c = b>2*t+d+u+(0 if j==76 else 1 if j==80 else (j-28)//12+4)
        if j==76 and needs_c and 128*d+b-(t+2)//3<292:
            continue
        if (j==76 or (j==88 and needs_c)) and a<=2 and 4<=h<=31:
            if t+u<=10 or (t+u<=11 and j==76 and needs_c and 128*d+b<648):
                continue
            if j==76:
                # If C is absent the exit uses at least one extra Byte
                # byte, so the prefix alone fits the tested budget.
                assert needs_c or (t+u<=11 and b>t+d+u+1)
                groups[2].add((j,h,h,b,t,u,d,k,a))
                continue
        if j in (80,92) and needs_c:
            if (j==80)!=(t==0) or 128*d+b-t<292:
                continue
            tests.add((h+t,t,u,d,(g-x)//3,min(s//24,1+u+(g-x)//24),b-t))
        else:
            key = (j,b,t) if j in (100,104) else 0
            minimum = max(1,h-min(s//24,2+u+(g-x)//24))
            groups[key].add((j,h,minimum,b,t,u,d,k,a))
    tests,_ = undominated(tests,set())
    patterns = []
    for key,rows in groups.items():
        _,small = undominated(set(),rows)
        flag = 1 if isinstance(key,tuple) else key
        patterns.extend((*row,flag) for row in small)
    assert (len(tests),len(patterns))=={'L':(23,50),'M':(14,64),'Q':(10,118),'H':(2,93)}[level]
    return tests,sorted(patterns,reverse=True)


def search(level):
    tests,patterns = cases(level)
    flags = ['-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND','-DQR_EXTRA']
    traverse(tests,patterns,'round-'+level,flags)
    print('Version 10-'+level,'requires at least',FLOORS[level],'expanded bits',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    labels()
    for level in PRICES:
        search(level)
