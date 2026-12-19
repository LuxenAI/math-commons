"""Price floors at a cell limit without enumerating segment or declaration counts."""
from csv import DictReader
from hashlib import sha256
from pathlib import Path

import optimize
from optimize import capacity

DATA=Path(optimize.__file__).resolve().parent/'out/native-frontier.csv'
# Strict B cutoff certified by native_disk.py, recorded in native_disk_gain.txt.
GAIN=2150


def ceil(x,y):
    return -(-x//y)


def round_up(value,n,mod):
    return value+(n-value)%mod


def floor(e,v,u,n,gain=GAIN):
    """Lower bound for a strict improvement at up to n cells."""
    assert 1<=n<=887 and 10<=u<v<=40
    x=capacity(v-1,e)+1
    g=round_up(gain,n,2)
    if v<=27:
        if x>43*n-270:
            return float('inf')
        z0=x+2*max(3,ceil(x-13*n+4,30))
        price=g-25*n+round_up(x,n,2)
    else:
        z0=x
        z=round_up(x,n,4)
        if z>45*n-276:
            return float('inf')
        if u<=26:
            price=round_up(ceil(105*z+110*g+2946-2709*n,112),n,2)
        else:
            price=round_up(z+ceil(16*(g-25*n)+12,15),n,4)
    return max(price,ceil(7482+2*z0,5))


def length(e,v,u,y,gain=GAIN):
    """First limit passing floor <= y within 67..887, or 888 if none."""
    assert 10<=u<v<=40
    x=capacity(v-1,e)+1
    if v<=27:
        t=(5*y-7482-2*x)//4
        if t<3:
            return 888
        n=max(67,ceil(x+270,43),ceil(x+4-30*t,13),ceil(x+gain-y,25))
    else:
        if 5*y<7482+2*x:
            return 888
        n=max(67,ceil(x+276,45))
        if u<=26:
            n=max(n,ceil(105*x+110*gain+2946-112*y,2709))
        else:
            n=max(n,ceil(16*gain+12+15*(x-y),400))
    if n>887:
        return 888
    # This necessary limit ignores congruences. One extra cell always
    # offsets every possible rounding penalty, including the wide deficit.
    return n+int(floor(e,v,u,n,gain)>y)


def bounds(gain=GAIN):
    with DATA.open(encoding='ascii') as src:
        for row in DictReader(src):
            e=row['level']
            v,u,n,last=(int(row[k]) for k in ('aligned_version','minimum_version',
                                             'minimum_cells','last_cells'))
            prices=list(map(int,row['prices_by_limit'].split()))
            assert n+len(prices)-1==last<=887
            # First surviving limit, with an attained upper endpoint.
            low=min(n,length(e,v,u,capacity(u,e),gain))
            yield 'length',e,v,u,0,low,n
            for limit,price in enumerate(prices,n):
                value=floor(e,v,u,limit,gain)
                lower=max(prices[-1],min(value,price))
                yield 'bits',e,v,u,limit,lower,price


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows=list(bounds())
    with DATA.with_name('native-frontier-bounds.csv').open(encoding='ascii') as src:
        expected=[(r['measure'],r['level'],int(r['aligned_version']),int(r['minimum_version']),
                   int(r['cell_limit'] or 0),int(r['lower_bound']),int(r['attained']))
                  for r in DictReader(src)]
    assert len(rows)==845 and rows==expected
    print('Formula and tabulated endpoints agree at B cutoff',GAIN)
    for measure in ('length','bits'):
        gaps=[y-x for m,e,v,u,n,x,y in rows if m==measure]
        print(measure,'questions',len(gaps),'exact',gaps.count(0),
              'maximum gap',max(gaps),'total gap',sum(gaps))
    print('Lower endpoints SHA256',sha256(''.join(f'{r[-2]}\n' for r in rows).encode('ascii')).hexdigest())


if __name__=='__main__':
    verify()
