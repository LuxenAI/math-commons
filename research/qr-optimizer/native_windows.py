"""Exact windows around a projected native shift with completed lead <= 3 or 4."""
from fractions import Fraction
from io import StringIO
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_limit import pages, table
from native_three import partition, four_classes
from native_short import LONG
from optimize import capacity

ROOT = Path(__file__).resolve().parent


def payload(lead=3):
    # Same partition as native_three.py. Its quality affects search size
    # only. The C++ checker builds the projection from the exact rules.
    local = list(table())
    symbol,prefix,_ = (partition if lead==3 else four_classes)(local)
    result = StringIO()
    print(len(local),file=result)
    for p,c,r,t,e,m,w in local:
        labels = pages(m,w)
        a = 31 if len(labels)>1 else labels[0]
        assert (m==8)==(a==20)
        print(p,c,r,t,e,a,file=result)
    print(*map(symbol,range(65536)),file=result)
    print(*map(prefix,range(512)),file=result)
    return result.getvalue()


def check(lead=3,*,band=None):
    args = [] if band is None else [str(band)]
    data = payload(lead)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'windows'
        run(['g++','-O3','-std=c++17',f'-DQUEUE_LIMIT={lead}',ROOT/'native_windows.cpp','-o',exe],check=True)
        print(check_output([exe,*args],text=True,input=data),end='')


def ceilings():
    for level,_,record,smaller,_,_ in LONG:
        best = Fraction((17+4*smaller)**2,(17+4*record)**2)
        margins = []
        survivors = []
        for u in range(1,40):
            for v in range(u+1,41):
                x = capacity(v-1,level)+1
                y = capacity(u,level)
                # The aligned tariff is always wide. Use a middle shifted
                # tariff through version 26 and a wide tariff thereafter.
                upper = y+3*(y//25) if u<10 else y
                slack = 5*upper-2*x-7060 if u<27 else 27*y-11*x-39200
                area = Fraction((17+4*u)**2,(17+4*v)**2)
                if area<best or v-u>record-smaller:
                    margins.append(-slack)
                    assert slack<0,(level,v,u,slack)
                if slack>=0:
                    survivors.append((area,v,u))
        fraction,v,u = min(survivors)
        drop = max(v-u for _,v,u in survivors)
        assert (fraction,drop)==(best,record-smaller)
        assert (best,record,smaller) in survivors
        print(level,'area saved',1-fraction,'at',v,'to',u,'max drop',drop,
              'better pairs excluded',len(margins),'minimum weighted margin',min(margins))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    ceilings()
