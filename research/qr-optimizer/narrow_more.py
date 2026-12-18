"""Version-10 bit bounds below the 600-point header threshold. See NARROW_MORE.md and NARROW_HIGH.md."""
from collections import Counter
from bridge import lower
from narrow_l import labels, profiles, traverse, undominated
from optimize import capacity
import pair_l

FLOORS = {'M':525, 'Q':423, 'H':336}
EXPECTED = {
    'M': (3,26,32,51,91,113,142,240,256,355,528,571),
    'Q': (10,13,26,46,56,86,147,182,246,365,418,504),
    'H': (2,11,31,39,57,123,129,171,238,357,468,563),
}


def reduce_cases(level):
    bound = FLOORS[level]
    x, z = capacity(9,level)+1, capacity(10,level)
    assert 4*(bound-1)-x < 704 and 8*(bound-1) < 5*x
    slack = 50*(bound-1)-11*(8*((x+7)//8))-6*(4*x-3*z)-5642
    assert slack < 600
    count = Counter()
    tests, patterns = set(), set()
    for y,j,h,t,u,d,b,g,f,a in profiles(level,bound):
        count[y] += 1
        spare = f-5642-234*a
        assert 0 <= spare <= slack and b > t and a <= 2
        # When this inequality fails we permit every final page.
        needs_c = b > 2*t+d+u+(1 if j<=84 else (j-28)//12+4)
        if j in (84,96) or (j in (76,88,100) and not t):
            continue
        if j==76 and needs_c and 128*d+b-(t+2)//3 < 292:
            continue
        if level!='H' and (j==76 or (j==88 and needs_c)):
            assert 4<=h<=31 and t+u<=11
            if t+u>9:
                assert j==76 and needs_c and 128*d+b<648
        elif j in (80,92) and needs_c:
            if (j==80)!=(t==0) or 128*d+b-t<292:
                continue
            omitted = min(spare//24,1+u+(g-x)//24)
            tests.add((h+t,t,u,d,(g-x)//3,omitted,b-t))
        else:
            omitted = min(spare//24,2+u+(g-x)//24)
            patterns.add((j,h,max(1,h-omitted),b,t,u,d,(g-x)//3+u+a,a))
    assert tuple(count[y] for y in range(lower(level),bound)) == EXPECTED[level]
    print(level,'profiles',sum(count.values()),'maximum slack',slack,flush=True)
    return undominated(tests,patterns,exact_100=(level=='H'))


def verify():
    labels()
    pair_l.verify()
    for level, floor in FLOORS.items():
        t, p = reduce_cases(level)
        flags = ('-DQR_SHORT','-DQR_HIGH') if level=='H' else ('-DQR_SHORT',)
        traverse(t,p,'narrow-'+level,flags)
        print('Version 10-'+level,'requires at least',floor,'expanded bits',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
