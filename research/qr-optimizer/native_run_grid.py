"""Integer QR bounds using a second cut on strict native shifts."""
from fractions import Fraction
from functools import cache
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_costcuts import BOUND, local
from optimize import capacity

LEFT, RIGHT = 17, 16
RUN_BOUND = LEFT + RIGHT


def verify():
    data = ''.join(' '.join(map(str,row))+'\n' for row in local())
    assert data.count('\n')==167358
    source = Path(__file__).with_name('native_costcuts.cpp')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'runs'
        run(['g++','-std=c++17','-O3',source,'-o',exe],check=True)
        # One per assignment run plus one per split inside a mode run.
        result = check_output([exe,str(LEFT),str(RIGHT),'1'],input=data,text=True)
    assert result.endswith(f'total {RUN_BOUND}\n')
    print(result,end='')
    grid()


def ceil(a,b):
    return -(-a//b)


@cache
def penalty(b,delta,d,bound=BOUND):
    """Least possible additional charge from declarations and splits."""
    outer = 1-delta
    best = 10**9
    for t in range(d+1):
        if 12+24*t>=best:
            break
        for h in range(t+1):
            e = max(1+t,RUN_BOUND+outer-t,
                    ceil(bound+258*outer-91*d-301*t-86*h,258))
            # A narrow Hanzi piece can have a one-bit Byte rebate.
            price = 12*e+(b-15)*t+(3 if b==27 else 4)*h
            best = min(best,price)
    return best


@cache
def minimum(x,a,b,bound=BOUND):
    """Minimize a relaxation of Y given that the aligned price is >= x."""
    low = 10**9
    for delta in (-1,0,1):
        for d in range(capacity(40,'L')//13+1):
            if 13*d>=low:
                break
            r = max(1,ceil(x-2*delta-13*d,a))
            r += (r+delta)&1
            rebate = (r+delta)//2 if b==27 else 0
            y = b*r+2*delta+13*d-rebate+penalty(b,delta,d,bound)
            low = min(low,y)
    return low


def grid():
    old = new = six = 0
    for level in 'LMQH':
        hits = []
        for v in range(2,41):
            x = capacity(v-1,level)+1
            a = 43 if v>27 else 41 if v>10 else 39
            for u in range(1,v):
                y = capacity(u,level)
                b = 31 if u>=27 else 29 if u>=10 else 27
                # First apply the original test in native_costcuts.py.
                aa,bb = max(a,41),max(b,29)
                yy = y+3*(y//25) if u<10 else y
                if 7*(aa*yy-bb*x)<(aa-bb)*(BOUND+14):
                    continue
                old += 1
                need = minimum(x,a,b)
                if need>y:
                    print('Additional exclusion',level,v,'to',u,'needs',need,'capacity',y)
                    continue
                new += 1
                hits.append((1-Fraction(4*u+17,4*v+17)**2,v,u))
        drops = sorted((v,u) for _,v,u in hits if v-u>=6)
        assert all(v-u==6 for v,u in drops)
        six += len(drops)
        print(level,len(hits),'survivors, area ceiling',max(hits),'six-version pairs',drops)
    assert (old,new,six)==(424,406,19)
    print('Previous and new counts',old,new,'six-version pairs',six)
    for level,v,u,want in (('Q',28,23,4914),('M',36,30,10989)):
        x = capacity(v-1,level)+1
        need = minimum(x,43,31 if u>=27 else 29)
        assert need==want
        print(level,v,'to',u,'aligned minimum',x,'competing minimum at least',
              need,'short by',need-capacity(u,level))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
