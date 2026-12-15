"""Transfer all current and future aligned price extrema to paired.py."""
from collections import Counter
from csv import writer
from itertools import product
from pathlib import Path

from area import records
from optimize import capacity


def verify():
    dest = Path('out/paired-bits.csv')
    dest.parent.mkdir(exist_ok=True)
    seen = set()
    exact = Counter()
    gaps = []
    with dest.open('w',newline='') as f:
        table = writer(f)
        table.writerow(['level','base_version','paired_version','paired_price_lower',
                        'paired_price_upper','divergent_price_lower','separation'])
        for level,b,w,price,x,v,bits,text,raw in records():
            assert (level,b) not in seen and w==v
            seen.add((level,b))
            assert x<=capacity(b,level) and price<=bits<=capacity(w,level)
            assert not any(c in text for c in ('\ufffd','\ufeff')) and bytes.fromhex(raw)
            s = 4 if b<=10 else 5
            prior = capacity(b-1,level) if b>1 else 0
            divergent = (prior+2028)//s+1
            gap = divergent-bits
            assert gap>0
            table.writerow([level,b,w,price,bits,divergent,gap])
            gaps.append((gap,level,b,bits,divergent))
            if price==bits:
                exact[level]+=1
            else:
                assert b==10 and level in 'LQ'
                print('Remaining interval',b,level,price,bits,'divergence costs at least',divergent)
    assert seen==set(product('LMQH',range(1,41)))
    assert sum(exact.values())==158 and exact['M']==40
    print('Smallest separation',min(gaps))
    print('Price extrema transferred',len(gaps),'exact',sum(exact.values()),dict(exact))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
