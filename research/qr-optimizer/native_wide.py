"""A separate unrestricted proof with both readings at wide widths."""
from fractions import Fraction
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from pathlib import Path

from native_carry import ROOT, prepare, table
from native_carry_audit import audit
from native_pair import SHIFT_FLOOR
from native_queue_bound import paired_floor
from optimize import capacity

LEFT, RIGHT = 584,724
BOUND = 27*(LEFT+RIGHT)


def grid():
    counts = []
    excluded = []
    open_pairs = []
    for e,p,q in [('L',39,25),('M',38,25),('Q',38,26),('H',39,28)]:
        live = []
        for v in range(11,41):
            x = capacity(v-1,e)+1
            for u in range(10,v):
                y = capacity(u,e)
                r = (x-y+29)//30 if v<=27 else 0
                if paired_floor(x+2*r,2,5,SHIFT_FLOOR)>y:
                    continue
                if u>=27:
                    need = paired_floor(x,11,27,BOUND)
                    if need>y:
                        excluded.append((e,v,u,need-y))
                        print('Excluded',e,v,'to',u,'X >=',x,'Y >=',need,'capacity',y)
                        continue
                side = Fraction(17+4*u,17+4*v)
                live.append((1-side**2,v,u))
                if side<Fraction(17+4*q,17+4*p):
                    open_pairs.append((e,v,u))
        area,v,u = max(live)
        drop = max(v-u for _,v,u in live)
        print(e,len(live),'survive, drop ceiling',drop,'area ceiling',area,'at',v,'to',u)
        counts.append(len(live))
    assert counts==[234,212,180,152]
    assert excluded==[('Q',40,27,1),('H',39,27,7),('H',40,28,4)]
    assert open_pairs==[('M',40,26),('Q',37,25),('H',37,26),('H',38,27)]
    print('Remaining candidates above attained area records',open_pairs)
    print('Total surviving drops',sum(counts))
    return excluded,open_pairs


def inputs():
    rows = list(table())
    data = prepare(rows,'wide',2,2,export=True)
    audit(rows,data,wide=True)
    return data


def finish(result):
    print(result,end='')
    assert BOUND==35316
    print('Disjoint residuals. 27 Y - 11 X >=',BOUND)
    grid()


def verify():
    data = inputs()
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'wide'
        run(['g++','-std=c++17','-DPRICE_SCALE=4671','-O3',
             ROOT/'native_carry.cpp','-o',exe],check=True)
        result = check_output([exe,str(LEFT),str(RIGHT)],input=data,text=True)
    finish(result)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
