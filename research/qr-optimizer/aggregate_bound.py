"""Version bounds independent of alignment, via aggregate character counts."""
from bisect import bisect_right
from fractions import Fraction
from functools import cache
from itertools import product
from pathlib import Path
import csv

from optimize import HEADER, PACK, band_of, capacity

MAX = capacity(40,'L')
LEVELS = 'LMQH'


@cache
def envelope(i,j):
    """Maximize the charged aligned bits at each candidate bit budget."""
    # Drop candidate ECI costs, allow arbitrary segment order and count.
    # Each phase holds the best total at exact cost t in that segment.
    cost = {4:(8,),**PACK}
    phases = {m:[[-1]*(MAX+1) for _ in seq] for m,seq in cost.items()}
    exact = [-1]*(MAX+1)
    exact[0] = 0
    b = 12+HEADER[4][i]
    for t in range(1,MAX+1):
        for m,seq in cost.items():
            states = phases[m]
            for k,bits in enumerate(seq):
                h = t-bits
                if h<0:
                    continue
                prev = states[k][h]
                if k==0 and h>=HEADER[m][j]:
                    v = exact[h-HEADER[m][j]]
                    if v>=0:
                        prev = max(prev,v+(HEADER[m][i] if m in (1,2) else 0))
                if prev<0:
                    continue
                x = bits if m in (1,2) else b+8 if m==4 else b+16
                states[(k+1)%len(seq)][t] = prev+x
                exact[t] = max(exact[t],prev+x)
    for t in range(1,MAX+1):
        exact[t] = max(exact[t],exact[t-1])
    return exact


def direct(i,j,limit):
    """Independent enumeration by segment lengths, for the short prefix."""
    items = set()
    for n in range(1,limit+1):
        for m,body in ((1,(10*n+2)//3),(2,(11*n+1)//2),(4,8*n),(8,13*n),(13,13*n)):
            y = HEADER[m][j]+body
            if y<=limit:
                x = HEADER[m][i]+body if m in (1,2) else n*(12+HEADER[4][i]+(8 if m==4 else 16))
                items.add((y,x))
    f = [0]
    for t in range(1,limit+1):
        f.append(max([f[-1]]+[f[t-y]+x for y,x in items if y<=t]))
    return f


def floor(level,v):
    if v==1:
        return 1,18
    # Every previous version must fail. Test the last smaller capacity
    # in each width band separately, and also use monotonicity in i.
    limits = [(band_of(u),capacity(u,level)) for u in sorted({min(v-1,w) for w in (9,26,40)})]
    for candidate in range(1,41):
        j = band_of(candidate)
        required = max(bisect_right(envelope(i,j),cap) for i,cap in limits)
        if required<=capacity(candidate,level):
            return candidate,required
    raise AssertionError('Missing feasible version')


def controls():
    """Check the count argument on a physical extremal pair and a known table."""
    from cases import cycle
    from optimize import certify
    from paired import first
    t,r = cycle(563)
    assert len(t)==563 and len(r)==565 and '\ufeff' not in t
    a,base,png = certify(t,r,'L',False)
    b,small,reduced = first(t,r,'L')
    assert (a,b,base.bits,small.bits)==(40,16,22504,4643)
    assert floor('L',40)==(16,4524)
    assert capacity(15,'L')==4184
    dest = Path('out/aggregate')
    dest.mkdir(parents=True,exist_ok=True)
    for name,picture in (('40-L',png),('16-L',reduced)):
        (dest/(name+'.png')).write_bytes(picture)
    print('L witness',a,b,base.bits,small.bits,'both readers',flush=True)

    # Recreate the example list in memory without requiring any prior output.
    from area import records
    counts = [0,0,0]
    seen = set()
    for level,v,_,_,_,b,y,text,h in records():
        assert '\ufeff' not in text and '\ufffd' not in text and (level,v) not in seen
        seen.add((level,v))
        w,z = floor(level,v)
        assert w<=b<=w+2 and y>=z
        counts[b-w]+=1
        for u in range(1,v):
            assert envelope(band_of(u),band_of(b))[y]>capacity(u,level)
    assert counts==[60,91,9] and len(seen)==160
    print('Existing witnesses at floor, +1, +2 versions',counts)


def verify():
    for i,j in product(range(3),repeat=2):
        f = envelope(i,j)
        assert f[:501]==direct(i,j,500)
        s = 4 if not i else 5
        assert all(x<=s*t for t,x in enumerate(f))
        last = max(t for t,x in enumerate(f) if x!=(s*8)*max(0,(t-HEADER[4][j])//8))
        assert last==(27 if j==0 else 43)
        print('Bands',i,j,'last departure from Byte ceiling',last,flush=True)
    dest = Path('out/aggregate.csv')
    dest.parent.mkdir(exist_ok=True)
    with dest.open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['level','base_version','version_floor','price_at_floor','area_floor'])
        for level in LEVELS:
            cells = []
            for v in range(1,41):
                w,y = floor(level,v)
                ratio = Fraction(17+4*w,17+4*v)**2
                writer.writerow([level,v,w,y,ratio])
                cells.append((ratio,v,w))
            best = min(cells)
            assert best==((Fraction(5929,28561),38,15) if level=='H' else (Fraction(529,2601),34,13))
            print(level,best,100*float(1-best[0]),'possible improvements',
                  [(u,v)for r,u,v in cells if r<Fraction(729,3481)])

    controls()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
