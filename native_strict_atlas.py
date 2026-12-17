"""Show the lead-two strict results and independently proved unlimited-lead floors."""
from csv import DictReader
from fractions import Fraction

from native_atlas import OUT,selector
from optimize import capacity

ARCHIVE = OUT/'native-strict-peak.zip'
DATA = OUT/'native-strict-prices.csv'
PAGE = OUT/'native-strict-prices.html'


def table(name):
    with (OUT/(name+'.csv')).open(encoding='ascii') as src:
        rows = list(DictReader(src))
    result = {(r['level'],int(r['aligned_version'])):r for r in rows}
    assert len(rows)==160 and set(result)=={(e,v) for e in 'LMQH' for v in range(1,41)}
    return result


def load():
    rows,limits = {},{}
    broad = table('native-records')
    strict = table('native-strict-grid')
    for key,r in table('native-strict-peak').items():
        e,v = key
        n,x,u,y = (int(r[k]) for k in ('cells','aligned_bits','minimum_version','minimum_bits'))
        assert 1<=u<=v<=40 and y<=capacity(u,e) and x<=capacity(v,e)
        assert v==1 or x>capacity(v-1,e)
        assert u==1 or y>capacity(u-1,e)
        rows[key] = n,x,u,y,1-Fraction(17+4*u,17+4*v)**2
        floor = max(int(t[key]['version_floor']) for t in (strict,broad))
        assert floor<=u
        low = None
        if floor==u:
            if v<=10:
                # The absolute shift floor exceeds every capacity at these widths.
                assert u==v and capacity(v,e)<(2103 if v<=9 else 2200)
                low = y
            else:
                low = capacity(u-1,e)+1
                if u<v:
                    band = 'middle' if u<=26 else 'wide'
                    low = max(low,int(strict[key][band+'_shift_floor_if_smaller']))
                # Only apply a broader price if it concerns the very same version.
                if u==int(broad[key]['attained_version']):
                    low = max(low,int(broad[key]['bit_floor_if_version_settled'] or 0))
            assert low<=y
        limits[key] = floor,low
    assert sum(u<v for (e,v),(_,_,u,_,_) in rows.items())==97
    print('Remaining strict destinations',sum(v-limits[e,v][0] for e,v in rows))
    print('Unrestricted grids',sum(limits[k][0]==r[2] for k,r in rows.items()),
          'prices',sum(limits[k][1]==r[3] for k,r in rows.items()))
    return rows,limits


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    selector(*load(),archive=ARCHIVE,data=DATA,page_path=PAGE,strict=True)
