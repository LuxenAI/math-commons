"""Finite QR ceilings at a completed reader lead of at most four."""
from hanzi_bound import fraction
from native_short import LONG
from native_three import verify
from native_windows import check
from optimize import capacity


def grid():
    for level,_,record,smaller,_,_ in LONG:
        best = fraction(record,smaller)
        margins = []
        survivors = []
        open_pairs = []
        for u in range(1,40):
            y = capacity(u,level)
            upper = y+3*(y//25) if u<10 else y
            for v in range(u+1,41):
                x = capacity(v-1,level)+1
                slack = 5*upper-2*x-6050
                area = fraction(v,u)
                if area<best or v-u>record-smaller:
                    if slack>=0:
                        open_pairs.append((v,u))
                    else:
                        margins.append((-slack,v,u))
                if slack>=0:
                    survivors.append((area,v,u))
        area,v,u = min(survivors)
        drop = max(v-u for _,v,u in survivors)
        assert (best,record,smaller) in survivors
        assert len(open_pairs)==dict(L=0,M=2,Q=3,H=7)[level]
        if level=='L':
            assert (area,drop)==(best,record-smaller)
            assert len(margins)==481 and min(margins)==(4,40,25)
            assert (2*(capacity(39,'L')+1)+6050+4)//5==capacity(25,'L')+1==10209
        print(level,'area ceiling',1-area,'at',v,'to',u,'maximum drop',drop,
              'better pairs excluded',len(margins),'closest exclusion',min(margins),
              'unresolved',sorted(open_pairs))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(4)
    check(4)
    grid()
