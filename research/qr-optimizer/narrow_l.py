"""Refine the physical version 10-L price floor. See NARROW_L.md."""
from collections import Counter, defaultdict
from subprocess import run, check_output

from bridge import lower
from larger import TMP, tables
from mappings import alphabet, HANZI, units
from onset import catalog
from optimize import capacity


FLOOR = 641


def profiles(level='L',stop=FLOOR):
    # h native cells, b non-ASCII Byte words, n total bytes in Byte
    # mode, t extra bytes, u saved base openings, d non-native excess.
    x = capacity(9,level)+1
    z = capacity(10,level)
    for y in range(lower(level),stop):
        # At most this much score remains after the retained interval.
        slack = 50*y-11*(8*((x+7)//8))-6*(4*x-3*z)-5642
        # The caller checks the actual spare score before deciding which
        # omitted headers and exterior joins a surviving profile can use.
        assert slack < 4*234
        for j in range(76,y,4):
            for h in range(1,(y-j)//13+1):
                n,rem = divmod(y-j-13*h,8)
                if rem:
                    continue
                for t in range(n+1):
                    # Every saved opening costs 264. Skipping a larger t
                    # is valid even if a Byte word uses more than two bytes.
                    if 50*j+24*h+174*t > slack+5642:
                        break
                    for u in range((slack+5642-50*j-24*h-174*t)//264+1):
                        for a in range(min(slack//234,n-t)+1):
                            g = 32*n+40*h-24*(t+u+a)
                            if g < x:
                                continue
                            for d in range(h+t+1):
                                p = 8*(2*h+n)+15*(h+t-d)+5*a
                                f = 50*y-11*g-6*p
                                if p < 4*x-3*z or f < 5642+234*a:
                                    continue
                                assert f==50*j+24*h+174*t+264*u+90*d+234*a
                                yield y,j,h,t,u,d,n-t-a,g,f,a


def labels():
    old=dict(alphabet())
    for c,xs in old.items():
        if c.isascii():
            continue
        row=units(c)
        if 20 in row and len(row[20])==1:
            assert xs=={row[20],c.encode()} and len(c.encode())==3
        if 20 in row and len(row[20])==2:
            assert all(x!=row[20] for e,x in row.items() if e!=20)
        if 29 in row:
            lead=row[29][0]
            assert (c in HANZI)==(161<=lead<=164 or 176<=lead<=250)
        if 29 in row or c in '·' or any(e in row for e in (*range(3,14),*range(15,19),21,22,23,24)):
            assert len(row.get(20,b''))!=1
    for direction in [1,-1]:
        exact,longer,seeds=catalog(old,direction)
        if direction==1:
            assert {(a,b) for r,(x,y,a,b,d) in seeds}=={(29,13),(29,4),(28,4),(26,4),(30,13)}
        else:
            assert {(a,b) for r,(x,y,a,b,d) in seeds}=={(26,4)}
        for r,(_,_,p,_,_) in seeds:
            if p==30:
                assert len(r)==1 and not any(a==30 and (r+y).startswith(x)
                                             for x,y,a,b,d in longer[r]|exact[r])
        for entries in exact.values():
            for x,y,a,b,d in entries:
                if direction==1 and len(x)>len(y) and (
                        x.endswith(y) or len(x)==len(y)+2 and x[1:2]==y):
                    assert a not in (26,28,30) and b!=8
                if a==0:
                    assert len(y)==1 and y!=b'\x83'
                    if len(x)>1 and x.endswith(y):
                        assert x==bytes.fromhex('83c3')
                if direction==1 and a in (26,28,29,30):
                    assert y[0]!=0x83
                if a in (26,28,29):
                    assert len(y)>1
                if a in (29,30) or 3<=a<=18 or 21<=a<=24:
                    assert all(v>=128 for v in y)
    print('First pages, native row eligibility and halfwidth alternatives checked')


def reduce_cases():
    count=Counter()
    tests=set()
    patterns=set()
    missing=Counter()
    for y,j,h,t,u,d,b,g,f,a in profiles():
        count[y]+=1
        # A declared single-byte page C is indispensable.
        assert b > 2*t+d+u+(1 if j<=84 else (j-28)//12+4)
        spare=f-5642-234*a
        # Test both the full price and any admissible retained price.
        for paid in (j,j-12):
            if paid<76:
                continue
            if paid!=j:
                if spare<600:
                    continue
                assert not a and spare<600+min(174,264) and paid<=96
                missing[paid]+=1
            if paid in (76,88):
                if j==76 and d<2:
                    continue  # pair_l.py, both orientations
                assert a<=2 and 10<=h<=31 and t+u<=11
                assert t+u<=10 or j==76 and d<5  # cannot be reverse
            elif paid in (80,92):
                if (paid==80)!=(t==0) or d==0:
                    continue
                assert spare<792
                omitted=min(spare//24,1+u+(g-1857)//24)
                tests.add((h+t,t,u,d,(g-1857)//3,omitted,b-t))
            elif paid in (84,96):
                continue
            elif paid==100 and t==0:
                continue
            else:
                assert j==paid and j in (100,104,108,112) and a<=2 and t<=4
                k=(g-1857)//3+u+a
                omitted=min(spare//24,2+u+(g-1857)//24)
                patterns.add((j,h,h-omitted,b,t,u,d,k,a))
    assert count=={626:4,627:10,628:19,629:44,630:66,631:86,632:152,633:176,
                   634:220,635:327,636:368,637:459,638:667,639:726,640:879}
    assert missing=={76:10,80:7,84:8,88:3,92:3,96:2}
    print('Possible omitted 12-bit headers',dict(missing))
    print('Surviving arithmetic profiles',dict(count))
    return undominated(tests,patterns)


def undominated(tests,patterns,exact_100=False):
    # Compare only matching header and native counts. Sort by the
    # minimum retained count, then by decreasing resource bounds.
    # A future row can never dominate a distinct earlier row.
    buckets = defaultdict(list)
    for row in sorted(set(patterns),key=lambda r:(r[2],)+tuple(-v for v in r[3:])):
        key=row[:2]+(row[3:5] if exact_100 and row[0]==100 else ())
        group=buckets[key]
        if not any(all(a<=b for a,b in zip(row[3:],other[3:])) for other in group):
            group.append(row)
    patterns=[r for group in buckets.values() for r in group]
    # A case with the same lengths and weaker limits covers the other.
    def covers(x,z):
        return x!=z and x[0]==z[0] and x[-1]==z[-1] and all(
            a>=b for a,b in zip(x[1:-1],z[1:-1]))
    tests={z for z in tests if not any(covers(x,z) for x in tests)}
    return sorted(tests),sorted(patterns)


def traverse(tests,patterns,tag='narrow',flags=()):
    print(len(tests),'GB tests and',len(patterns),'header patterns',flush=True)
    TMP.mkdir(exist_ok=True)
    path=TMP/(tag+'-transitions.txt')
    tables(path)
    binary=TMP/(tag+'-search')
    run(['g++','-Wall','-Wextra','-std=c++20','-O3',*flags,'narrow_l.cpp','-o',str(binary)],check=True)
    cases=TMP/(tag+'-cases.txt')
    cases.write_text(''.join(' '.join(map(str,row))+'\n' for row in tests))
    extra=TMP/(tag+'-patterns.txt')
    extra.write_text(''.join(' '.join(map(str,row))+'\n' for row in patterns))
    with path.open() as data:
        result=check_output([str(binary),str(cases),str(extra)],stdin=data,text=True)
    lines=result.splitlines()
    assert sum(row.startswith('Cells ') for row in lines)==len(tests)
    assert sum(row.startswith('Headers ') for row in lines)==2*len(patterns)
    assert sum(row.startswith('Byte prefix ') for row in lines)==2
    assert lines[-1]=='All GB2312 cases excluded'
    print(result,end='')


def verify():
    import neutral_l, pair_l
    neutral_l.verify()
    pair_l.verify()
    labels()
    tests,patterns=reduce_cases()
    traverse(tests,patterns)
    print('Version 10-L needs at least',FLOOR,'expanded bits')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
