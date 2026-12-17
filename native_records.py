"""Check a lower bound for every destination, without a completed-lead cap."""
from csv import writer
from fractions import Fraction
from functools import cache
from pathlib import Path

from native_atlas import load
from native_bands import EXACT
from native_transfer import middle as transfer
from native_run_floor import DECLARATIONS as RUNS,SEGMENTS
from native_queue_bound import paired_floor
from optimize import capacity

OVERHEAD = 12*RUNS+14*SEGMENTS+8
MINIMUM = 67
SHIFT_OVERHEAD = 1355
MIDDLE = 7263  # Sharp for a single shift at any lead.
COVER = 7482  # All cheaper shifts stay in the previously optimized graph.
WIDE = 41360
WIDE_COVER = 42113
OUT = Path(__file__).resolve().parent/'out/native-records.csv'


@cache
def price(v,e,wide,middle_bound=COVER,wide_bound=WIDE_COVER):
    """First possible Y for a strict improvement over the lead-four table."""
    assert 10<=v<=40
    x = capacity(v-1,e)+1
    extra = 2*SEGMENTS if wide else 0
    low = max(paired_floor(x,2,5,middle_bound),13*MINIMUM+OVERHEAD)+extra
    if wide:
        low = max(low,paired_floor(x,11,27,wide_bound))
    # At wide widths each header costs a multiple of four bits.
    modulus = 4 if wide and v>=28 else 2
    for y in range(low,capacity(40,'L')+1):
        k = x+(y-x)%modulus
        middle = y-extra
        n = (middle-OVERHEAD)//13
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


def band_floor(v,e,first):
    """Refine a necessary middle price using the middle/middle coverage proof."""
    x = capacity(v-1,e)+1
    limit = capacity(26,e)
    if v<=27:
        return max(first,(EXACT+18*x+42)//43)
    # An improvement at a middle destination cannot exceed the last
    # middle capacity. Examine every smaller budget, including both parities.
    for b in range(first,limit+1):
        top = transfer(x,b,overhead=SHIFT_OVERHEAD)[1]
        # A record requires a shift outside the covered graph. Below
        # another aligned cell's charge the shift takes the entire input.
        if top<EXACT+25*39:
            top = transfer(x,b,overhead=SHIFT_OVERHEAD+12)[1]
        if top>=EXACT:
            return b
    return max(first,limit+1)


def analyze(rows,middle_bound=COVER,wide_bound=WIDE_COVER):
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
                p = band_floor(v,e,p)
                possible = [d for d in range(10,v)
                            if d>=u or (p if d<=26 else q)<=capacity(d,e)]
                left += len(possible)
                a = min(possible,default=v)
                # Only when the grid is settled do we report a bit interval.
                # An aligned route cannot beat the minimum over lead-four inputs.
                low = min(y,p if u<=26 else q) if a==u else None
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
    if (middle_bound,wide_bound)==(COVER,WIDE_COVER):
        assert (left,solved,exact)==(717,160,160)
        assert all(u==a for _,_,a,u,*_ in answers)
    print('Surviving smaller destinations',left,'of',total)
    print('Exact versions',solved,'exact prices',exact)
    remaining = [(v,e,low,y) for e,v,a,u,low,y in answers if low!=y]
    print('Remaining bit intervals',remaining)
    if (middle_bound,wide_bound)==(COVER,WIDE_COVER):
        assert not remaining
    return answers


def verify():
    from native_score import LIMIT
    assert (RUNS,SEGMENTS,OVERHEAD)==(31,32,828)
    assert MIDDLE<LIMIT<COVER and COVER==7482
    assert (EXACT,SHIFT_OVERHEAD)==(63663,1355)
    print('Thresholds for strict improvements D A E',COVER,EXACT,WIDE_COVER)
    print('Lower bounds on declarations, segments and middle overhead',RUNS,SEGMENTS,OVERHEAD)
    rows = load()
    answers = analyze(rows)
    # Price a prescribed one-bit overflow beyond 39-L. Requiring
    # X=22497 also forces the middle competing price to be odd.
    x = capacity(39,'L')+1
    y = 10497
    d = transfer(x,y-1,one=True)[0]
    assert (x,d)==(22497,COVER-1)
    assert y<=capacity(26,'L') and y>capacity(25,'L')
    print('Exact one-bit overflow 40-L to 26-L',x,y,'cheaper D ceiling',d)
    with OUT.open('w',encoding='ascii',newline='') as out:
        csv = writer(out,lineterminator='\n')
        csv.writerow(('level','aligned_version','version_floor','attained_version',
                      'bit_floor_if_version_settled','attained_bits'))
        csv.writerows(answers)
    for e,v,u in [('L',40,25),('M',40,26),('Q',37,25),('H',37,26),('H',38,27),('L',29,19)]:
        p = price(v,e,u>=27)
        cap = capacity(u,e)
        assert p>cap
        print(v,e,'to',u,'needs',p,'capacity',cap,'miss by',p-cap)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
