"""Exact expanded prices and versions given base minimum versions 11..40."""
from pathlib import Path
import csv

from cases import cycle
from cuts import proofs
from frontier_m import POINTS
from optimize import capacity,certify,first,solve
from projection import floor


def least_level_version(bits,level):
    return next(v for v in range(1,41) if bits<=capacity(v,level))


def extremum(level,v):
    """Return lower version, lower price and the candidate attaining both."""
    assert 11<=v<=40
    prior=capacity(v-1,level)
    threshold=prior+1
    if level=='H' and v in (11,12):
        # H version 11 requires a narrow base price >800. The sharp
        # narrow table through 325 gives X<=800. Version 12 requires
        # a wide base price >1120, excluded through 349 in long_prices.
        p=326 if v==11 else 350
        if v==11:
            assert capacity(9,level)==800
        else:
            assert prior==1120
        _,t,h=next(r for r in POINTS if r[0]==p)
        return least_level_version(p,level),p,(t,bytes.fromhex(h))
    # Version 9 must fail independently of the upper width bands.
    low=capacity(9,level)+1
    if low>=969:
        narrow_floor=8*((low+39)//32)+113
    else:
        narrow_floor=0
    # Base price at the widest band is at least the preceding capacity
    # plus one. Both wider widths only increase its price.
    if threshold>=1265:
        n=(threshold+55)//40
        y0=max(narrow_floor,8*n+113)
        y1=8*n+139
    else:
        assert level=='Q' and v==11 and narrow_floor==385
        y0=narrow_floor
        y1=0
    n=max((threshold+55)//40,(low+39)//32)
    assert n>=32 and 40*n-16<=capacity(v,level)
    if y0<=capacity(9,level):
        price=y0
        dest=least_level_version(price,level)
    else:
        assert y1>=y0 and y1>capacity(9,level)
        price=y1
        dest=least_level_version(price,level)
        assert 10<=dest<=26
    return dest,price,cycle(n)


def rows(verify=False):
    dest=Path('out/long-versions')
    if verify:
        dest.mkdir(parents=True,exist_ok=True)
    for level in 'LMQH':
        for v in range(11,41):
            w,price,case=extremum(level,v)
            old=first(*case,level,False)
            new=first(*case,level,True)
            assert old[0]==v and (new[0],new[1].bits)==(w,price),(level,v,w,price,old[0],new[0])
            for flag,(version,plan) in ((False,old),(True,new)):
                b=int(version>=10)+int(version>=27)
                assert list(proofs(*case,flag))[b]['bits']==plan.bits
                if verify:
                    if flag:
                        bounds=[floor(*case,k) for k in range(b+1)]
                        assert bounds[-1]==price
                        assert all(bounds[int(k>=10)+int(k>=27)]>capacity(k,level) for k in range(1,w))
                    actual,actual_plan,png=certify(*case,level,flag)
                    assert actual==version and actual_plan.bits==plan.bits
                    (dest/f'{level}{v}-{"expanded" if flag else "base"}.png').write_bytes(png)
            yield level,v,old[1].bits,w,price,case[0],case[1].hex()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    Path('out').mkdir(exist_ok=True)
    with Path('out/long-versions.csv').open('w',newline='') as stream:
        table=csv.writer(stream)
        table.writerow(['level','base_version','example_base_price','min_version',
                        'min_price','text','hex'])
        count=0
        for record in rows(True):
            table.writerow(record)
            count+=1
            if count%10==0:
                print(count,*record[:5],flush=True)
        assert count==120
