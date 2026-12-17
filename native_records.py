"""Check a lower bound for every destination, without a completed-lead cap."""
from collections import defaultdict
from csv import writer
from fractions import Fraction
from functools import cache
from pathlib import Path

from native_atlas import load
from native_limit import table
from native_queue_bound import paired_floor
from native_unbounded import bound
from optimize import capacity

RUNS = 24
MINIMUM = 67
MIDDLE = 7055
WIDE = 39204
OUT = Path(__file__).resolve().parent/'out/native-records.csv'


def declarations():
    """Use the whole local relation, including middle dots."""
    front,back = defaultdict(list),defaultdict(list)
    for p,c,r,t,e,m,w in table():
        out = tuple(x for x in (t&65535,t>>16) if x)
        front[p,c].append((r,out,e,m))
        back[r,out].append((p,c,e,m))
    assert sum(map(len,front.values()))==167895
    assert RUNS==12+12
    bound((front,back),12,12,(0,1,0))


@cache
def price(v,e,wide,middle_bound=MIDDLE,wide_bound=WIDE):
    """First possible shifted Y at the indicated widths, before padding."""
    assert 10<=v<=40
    x = capacity(v-1,e)+1
    extra = 2*RUNS if wide else 0
    low = max(paired_floor(x,2,5,middle_bound),13*MINIMUM+26*RUNS)+extra
    if wide:
        low = max(low,paired_floor(x,11,27,wide_bound))
    # At wide widths each header costs a multiple of four bits.
    modulus = 4 if wide and v>=28 else 2
    for y in range(low,capacity(40,'L')+1):
        k = x+(y-x)%modulus
        middle = y-extra
        n = (middle-26*RUNS)//13
        n -= (n-y)%modulus
        if n<MINIMUM:
            continue
        if v<=27:
            # The original input cannot fit v-1 at the previous widths.
            # Charge at most 30 per aligned run, at least two extra at wide.
            r = max(1,(k-13*n+29)//30)
            if r>n:
                continue
            k += 2*r
        if k>45*n or 5*middle-2*k<middle_bound:
            continue
        if wide and 27*y-11*k<wide_bound:
            continue
        return y
    raise AssertionError('No lower bound in range')


def analyze(rows,middle_bound=MIDDLE,wide_bound=WIDE):
    solved = exact = left = total = 0
    answers = []
    for e in 'LMQH':
        best = Fraction(0)
        ceilings = []
        for v in range(1,41):
            n,x,u,y,area = rows[e,v]
            best = max(best,area)
            if v<=9:
                a,low = v,y
            else:
                p,q = (price(v,e,w,middle_bound,wide_bound) for w in (False,True))
                assert p<=q
                possible = [d for d in range(10,v)
                            if (p if d<=26 else q)<=capacity(d,e)]
                left += len(possible)
                a = min(possible,default=v)
                # Only when the grid is settled do we report a bit interval.
                # An aligned route cannot beat the minimum over lead-four inputs.
                low = min(y,p if u<=26 else q) if a==u else None
                if u<v:
                    assert (p if u<=26 else q)<=y
            assert a<=u
            assert low is None or low<=y
            solved += a==u
            exact += low==y
            if a==u:
                assert a==1 or low>capacity(a-1,e)
            answers.append((e,v,a,u,low,y))
            ceilings.append((1-Fraction(17+4*a,17+4*v)**2,v,a))
            total += v-1
        drop = max(v-rows[e,v][2] for v in range(1,41))
        assert max(ceilings)[0]==best
        assert max(v-a for _,v,a in ceilings)==drop
        print(e,'area ceiling',max(ceilings),'attained',best,
              'version drop ceiling',max(v-a for _,v,a in ceilings))
    assert len(answers)==160 and total==3120
    if (middle_bound,wide_bound)==(MIDDLE,WIDE):
        assert (left,solved,exact)==(734,143,58)
        assert all(0<=u-a<=1 for _,_,a,u,*_ in answers)
    print('Surviving smaller destinations',left,'of',total)
    print('Exact versions',solved,'exact prices',exact)
    print('Unresolved',[(e,v,a,u) for e,v,a,u,*_ in answers if a<u])
    return answers


def verify():
    declarations()
    rows = load()
    answers = analyze(rows)
    with OUT.open('w',encoding='ascii',newline='') as out:
        csv = writer(out,lineterminator='\n')
        csv.writerow(('level','aligned_version','version_floor','attained_version',
                      'bit_floor_if_version_settled','attained_bits'))
        csv.writerows(answers)
    for e,v,u in [('L',40,25),('M',40,26),('Q',37,25),('H',37,26),('H',38,27)]:
        p = price(v,e,u>=27)
        cap = capacity(u,e)
        assert p>cap
        print(v,e,'to',u,'needs',p,'capacity',cap,'miss by',p-cap)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
