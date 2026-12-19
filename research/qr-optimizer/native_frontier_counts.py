"""Necessary counts for improving any lead-three QR length or bit price."""
from argparse import ArgumentParser
from csv import DictReader,writer
from functools import cache
from hashlib import sha256
from io import StringIO
from pathlib import Path

from native_atlas import OUT
from native_records import COVER,EXACT,WIDE_COVER,SHIFT_OVERHEAD,SEGMENTS,OVERHEAD
from optimize import capacity

DATA = OUT/'native-frontier.csv'
BOUNDS = OUT/'native-frontier-bounds.csv'
RECORD = Path(__file__).with_name('native_disk_gain.txt')
EXACT_COUNTS = {0:(6,269,15,6),2074:(64,652,68,60),2150:(88,724,92,86)}


def proved_gain():
    """Strict B cutoff of the recorded disk search. Rerun native_disk.py to check it."""
    lines = RECORD.read_text(encoding='ascii').splitlines()
    assert lines[0]=='Strict B target 2150 left 855 right 1295'
    assert lines[1]=='Mark any lead above three'
    assert lines[-3:]==['Marked joins below threshold 0','Long matches 0',
                        'Certified strict cutoff 9546000']
    assert 9546000==4440*2150
    return 2150


GAIN = proved_gain()


def ceil(x,y):
    return -(-x//y)


@cache
def joint(e,v,u,N,y,deficit=True):
    """Return maximum relaxed B at most N cells and y bits, or -1 if empty."""
    x = capacity(v-1,e)+1
    best = -1
    for n in range(N,66,-1):
        if n*(45 if v>=28 else 43)<x:
            break
        # Middle competing price M has the parity of n. A wide budget
        # must pay two extra bits for every one of s >= 32 headers.
        m = y if u<27 else min(y-2*SEGMENTS,(15*y+13*n)//16)
        m -= (m-n)%2
        if m<max(2200,13*n+OVERHEAD):
            continue
        if 25*n+m-x+(2*n if v>=28 else 0)<=best:
            break
        for r in range(n-2*deficit,2,-1):
            base = 13*n+32*r
            slack = base-x-(2*r if v<28 else 0)
            if slack<4:
                break
            # Aligned Kanji runs must be separated. Middle overhead is
            # at least 14k + 18(k-1) + 12*31 for k such runs.
            kmax = min((r+1)//2,slack//4,(m-13*n-354)//32)
            # Use the optimistic m before trying individual counts.
            # B - 14k = 12n + M - 30r - 10k.
            kmax = min(kmax,(12*n+m-30*r-1473+5*n//4440)//10)
            for k in range(kmax,0,-1):
                if deficit and 30*(n-r)+4*k<270:
                    break
                z = base-4*k
                p = z-2*r
                if 25*n+m-p<=best or 5*m-2*z<COVER or 43*m-18*p<EXACT:
                    break
                if u>=27 and 27*y-11*z<WIDE_COVER:
                    break
                if m+8*z<373*r+18+SHIFT_OVERHEAD:
                    continue
                smin = max(SEGMENTS,2*k-1,ceil(WIDE_COVER+11*z-27*m,54))
                for s in range(smin,n+1):
                    high = y-2*s if u>=27 else m
                    if 13*n+14*s+380>high or 25*n+high-p<=best:
                        break
                    # a counts extra Kanji segments, h unchanged assignments
                    # at segment boundaries. The middle price is baseY-4(a+3h).
                    amax = min(n-r,s-k-max(2,k-1))
                    hmax = min(2*k,s-31)
                    if amax<0:
                        continue
                    baseY = 13*n+30*s-4*k
                    g = ceil(baseY-high,4)
                    h = max(1,ceil(g-amax,3))
                    if h>hmax:
                        continue
                    a = max(0,g-3*h)
                    assert 0<=a<=amax
                    M = baseY-12*h-4*a
                    assert M<=m
                    if M+8*z<373*r+18+SHIFT_OVERHEAD:
                        continue
                    if 5*M-2*z<COVER or 43*M-18*p<EXACT or 27*(M+2*s)-11*z<WIDE_COVER:
                        continue
                    # Any shift earns 14 units of credit per aligned Kanji run.
                    # At fixed n,p,k the test gets easier as M increases.
                    if 4440*(25*n+M-p-14*k)+5*n<4440*1473:
                        continue
                    best = max(best,25*n+M-p)
    return best


def boundary(low,high,possible):
    """First surviving proposal, with high already attained."""
    while low<high:
        mid = (low+high)//2
        if possible(mid):
            high = mid
        else:
            low = mid+1
    return low


def bounds(gain,deficit=True):
    with DATA.open(encoding='ascii') as f:
        for row in DictReader(f):
            e = row['level']
            v,u,n = (int(row[k]) for k in ('aligned_version','minimum_version','minimum_cells'))
            prices = list(map(int,row['prices_by_limit'].split()))
            y = capacity(u,e)
            length = boundary(67,n,lambda size:joint(e,v,u,size,y,deficit)>=gain)
            yield 'length',e,v,u,0,length,n,joint(e,v,u,n-1,y,deficit)
            for size,price in enumerate(prices,n):
                low = boundary(prices[-1],price,lambda q:joint(e,v,u,size,q,deficit)>=gain)
                yield 'bits',e,v,u,size,low,price,joint(e,v,u,size,price-1,deficit)


def verify(gain=GAIN):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert gain>=0 and (COVER,EXACT,WIDE_COVER,SHIFT_OVERHEAD)==(7482,63663,42113,1355)
    print('Certified strict B cutoff' if gain else 'Baseline ignoring B coverage',gain)
    buf = StringIO()
    out = writer(buf,lineterminator='\n')
    out.writerow(('measure','level','aligned_version','minimum_version','cell_limit',
                  'lower_bound','attained','max_B_for_improvement'))
    length,price = [],[]
    complete,curves = {},{}
    for kind,e,v,u,size,lo,hi,score in bounds(gain):
        assert (score<gain)==(lo==hi)
        out.writerow((kind,e,v,u,size or '',lo,hi,score))
        key = e,v
        if kind=='length':
            length.append((hi-lo,key,lo,hi))
            complete[key] = lo==hi
            curves[key] = True
        else:
            price.append((hi-lo,key,size,lo,hi))
            curves[key] &= lo==hi
            complete[key] &= lo==hi
    assert (len(length),len(price),len(curves))==(102,743,102)
    exact = (sum(r[0]==0 for r in length),sum(r[0]==0 for r in price),
             sum(curves.values()),sum(complete.values()))
    print('Exact lengths, prices, curves over listed limits, curves including length',*exact)
    print('Largest length and price gaps',max(length),max(price))
    print('Sum of price gaps',sum(r[0] for r in price))
    prior = {(e,v):lo for kind,e,v,u,size,lo,hi,score in bounds(gain,False) if kind=='length'}
    raised = [lo-prior[key] for gap,key,lo,hi in length]
    assert min(raised)>=0
    print('Floors raised by the aligned deficit, total cells',sum(bool(q) for q in raised),sum(raised))
    data = buf.getvalue().encode('ascii')
    print('SHA256',sha256(data).hexdigest())
    assert exact==EXACT_COUNTS[gain]
    if gain==GAIN:
        BOUNDS.write_bytes(data)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--gain',type=int,default=GAIN,choices=sorted(EXACT_COUNTS),help='Use 0 or 2074 to reproduce an earlier bound')
    verify(**vars(parser.parse_args()))
