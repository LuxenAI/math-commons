"""A lower bound from the minimum number of Byte runs. See WIDTHS.md."""
from collections import Counter, defaultdict

import narrow_more
from cuts import factors
from mappings import HANZI, units
from narrow_l import profiles, traverse, undominated
from neutral_l import candidates
from optimize import capacity, certify, solve


FLOORS = {'M':528, 'Q':426, 'H':340}


def width(runs, native):
    return 8*runs - 6*native


def controls():
    # Two equality families, including a physical version 10-H symbol.
    for c,word,page in [('駅',bytes.fromhex('8977'),20), ('ط',b'\xd8',24), ('א',b'\xe0',10)]:
        assert {a for a,x in units(c).items() if x==word} == {page}
        assert all(len(x)>=len(word) for x in units(c).values())
    for count in range(1, 13):
        alternate = 'אط'*count, bytes.fromhex('e0d8')*count
        ax,az = (solve(*alternate,w,False).bits for w in (0,1))
        assert (ax,az) == (64*count,80*count)
        assert az-ax == width(2*count,0)
        text = '駅ط'*count
        raw = bytes.fromhex('8977d8')*count
        x, z = (solve(text,raw,w,False).bits for w in (0,1))
        assert (x,z) == (69*count,79*count)
        assert z-x == width(2*count,count)
    for expanded in (False,True):
        v,plan,_ = certify(text,raw,'H',expanded)
        assert plan.bits <= z
        if not expanded:
            assert v == 10 and plan.bits == z
    print('Width equality at 12 lengths including 10-H',x,z,z-x)

    # Exercise the same necessary condition on older and current witnesses.
    import v10, v10_shorter, v10_further, v10_qh
    total = 0
    for source,levels in [(v10,'LMQH'),(v10_shorter,'LM'),(v10_further,'LM'),(v10_qh,'QH')]:
        for level in levels:
            text,raw = source.example(level)
            x,z = (solve(text,raw,w,False).bits for w in (0,1))
            bounds = []
            for _,chain in factors(text,raw,False):
                runs = native = 0
                common = set()
                for c,(word,_) in zip(text,chain,strict=True):
                    if c.isascii():
                        continue
                    pages = {e for e,d in units(c).items() if d==word}
                    assert pages
                    if not common & pages:
                        common = pages
                        runs += 1
                    else:
                        common &= pages
                    native += len(word)==2 and (20 in pages or HANZI.get(c)==word)
                bounds.append(width(runs,native))
            # At least one factorization realizes the minimum Z.
            assert min(bounds) <= z-x
            total += 1
    assert total == 10
    print('Version 10 witnesses checked',total)


def neutral(level):
    x,z = capacity(9,level)+1,capacity(10,level)
    counts = Counter()
    for y,mode,a,j,h,t,u,d,p,b in candidates(level,FLOORS[level]-1):
        counts['all'] += 1
        assert mode == 1
        if p-min(5,5*a-4)<4*x-3*z:
            continue
        counts['width'] += 1
        assert width(b+h-u,h+t-d) > z-x
    assert (counts['all'],counts['width']) == {'H':(32,16),'M':(73,0),'Q':(16,0)}[level]
    print(level, 'neutral',dict(counts))


def cases(level):
    x,z = capacity(9,level)+1,capacity(10,level)
    lo,stop = narrow_more.FLOORS[level],FLOORS[level]
    assert 4*(stop-1)-x < 704 and 8*(stop-1) < 5*x
    tests = set()
    groups = defaultdict(set)
    counts = Counter()
    for y,j,h,t,u,d,b,g,f,a in profiles(level,stop):
        if y<lo:
            continue
        counts['profiles'] += 1
        if width(b+h-u,h+t-d)>z-x:
            counts['width'] += 1
            continue
        spare = f-5642-234*a
        assert 0 <= spare < 792 and b>t
        k = (g-x)//3+u+a
        if spare>=600 and j>=88:
            counts['omitted'] += 1
            assert not a
            groups[0].add((j-12,h,max(1,h-(spare-600)//24),b,t,u,d,k,a))
        needs_c = b>2*t+d+u+(1 if j<=84 else (j-28)//12+4)
        if level in 'MQ' and j==76:
            # At least one excess byte belongs to the starting page.
            needs_c = b>2*t+d+u
        if j in (84,96) or (j in (76,88,100) and not t):
            continue
        if j==76 and needs_c and 128*d+b-(t+2)//3<292:
            continue
        if (j==76 or (j==88 and needs_c)) and a<=2 and 4<=h<=31:
            if t+u<=(10 if level in 'MQ' else 9) or (t+u<=11 and j==76 and needs_c and 128*d+b<648):
                counts['prefix'] += 1
                continue
        if j in (80,92) and needs_c:
            if (j==80)!=(t==0) or 128*d+b-t<292:
                continue
            omitted = min(spare//24,1+u+(g-x)//24)
            tests.add((h+t,t,u,d,(g-x)//3,omitted,b-t))
        else:
            minimum = max(1,h-min(spare//24,2+u+(g-x)//24))
            # Keep exact b,t for each group eligible for endpoint checks.
            exact = (j,b,t) if j in (100,104) else 0
            groups[exact].add((j,h,minimum,b,t,u,d,k,a))
    expected = {'M':(2732,238,608,61), 'Q':(2410,194,405,49), 'H':(3625,1241,259,65)}
    assert tuple(counts[c] for c in ('profiles','width','prefix','omitted')) == expected[level]
    print(level,dict(counts),flush=True)
    tests,_ = undominated(tests,set())
    patterns = []
    for key,rows in groups.items():
        _,reduced = undominated(set(),rows)
        patterns.extend((*row,int(bool(key))) for row in reduced)
    assert (len(tests),len(patterns)) == {'M':(49,121),'Q':(15,228),'H':(32,351)}[level]
    return tests,sorted(patterns,reverse=True)


def search(level):
    neutral(level)
    tests,patterns = cases(level)
    flags = ['-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH']
    if level in 'MQ':
        flags.append('-DQR_EXTRA')
    traverse(tests,patterns,'width-'+level,flags)
    print('Version 10-'+level,'requires at least',FLOORS[level],'expanded bits',flush=True)


def verify():
    controls()
    narrow_more.labels()
    for level in FLOORS:
        search(level)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
