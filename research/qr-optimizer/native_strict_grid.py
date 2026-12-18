"""Arithmetic screen for strict QR version changes without a limit on reader lead."""
from functools import cache
from fractions import Fraction
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from pathlib import Path
from csv import writer

from native_strict import ROOT,WEIGHTS,SCALE,EXTRA,certificate,local,trim
from native_run_floor import DECLARATIONS
from native_absolute import MINIMA

from native_run_grid import ceil, RUN_BOUND
from optimize import capacity

MID = 13839
WIDE = 18072

@cache
def penalty(b,delta,d,middle,wide):
    """Minimum additional cost over a relaxation of the split counts."""
    outer = 1-delta
    best = 10**9
    for t in range(d+1):
        if 12*max(DECLARATIONS+outer,1+t)+(b-15)*t>=best:
            break
        for h in range(t+1):
            e = max(DECLARATIONS+outer,1+t,RUN_BOUND+outer-t,
                    ceil(middle-91*d-301*t-86*h,258)+outer,
                    ceil(wide-91*d-401*t-100*h,301)+outer)
            best = min(best,12*e+(b-15)*t+4*h)
    return best


def strict_minimum(x,a,b,middle=MID,wide=WIDE):
    """Unpadded competing bits needed for a shift given that X >= x."""
    assert a in (39,41,43) and b in (29,31)
    low = 10**9
    for delta in (-1,0,1):
        for d in range(capacity(40,'L')//13+1):
            if 13*d>=low:
                break
            r = max(1,ceil(x-2*delta-13*d,a),67+1-delta-d)
            r += (r+delta)&1
            low = min(low,b*r+2*delta+13*d+penalty(b,delta,d,middle,wide))
    return max(low,MINIMA[1 if b==29 else 2])


def verify_cuts():
    rows = trim(list(local()))
    base = certificate(rows)
    data = ''.join(' '.join(map(str,row))+'\n' for row in rows)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'strict'
        for name,f,r,cost,bound in (('Middle',6130,7460,258,MID),('Wide',7105,8575,301,15972)):
            options = ['-DSTRICT_WIDE'] if name=='Wide' else []
            run(['g++','-std=c++17','-O3',*options,ROOT/'native_strict.cpp','-o',exe],check=True)
            joined = base+(cost-258)*SCALE
            n = capacity(40,'L')//13
            assert n==1819 and f+r+ceil(joined-EXTRA*(n-1),SCALE)==bound
            log = check_output([exe,str(f),str(r),WEIGHTS],input=data,text=True)
            assert log.endswith(f'total {(f+r)*SCALE}\n')
            print(log,end='')
            print(name,'charge at least',bound,'through',n,'cells')


def grid():
    assert DECLARATIONS==31 and RUN_BOUND==33 and MINIMA==(2103,2200,2296)
    allowed = total = six = 0
    rows = []
    for e in 'LMQH':
        pairs = []
        for v in range(1,41):
            x = capacity(v-1,e)+1 if v>1 else 1
            a = 43 if v>27 else 41
            m = strict_minimum(x,a,29) if v>10 else None
            w = strict_minimum(x,a,31) if v>27 else None
            first = v
            for u in range(1,v):
                total += 1
                if u<=9:
                    continue
                y = w if u>=27 else m
                if y<=capacity(u,e):
                    pairs.append((1-Fraction(4*u+17,4*v+17)**2,v,u))
                    first = min(first,u)
            rows.append((e,v,first,m,w))
        drops = sorted((v,u) for _,v,u in pairs if v-u>=6)
        assert all(v-u==6 for v,u in drops)
        print(e,len(pairs),'survivors, area ceiling',max(pairs),'six-version pairs',drops)
        allowed += len(pairs)
        six += len(drops)
    assert (total,allowed,six)==(3120,360,8)
    print('Surviving destinations',allowed,'of',total,'six-version pairs',six)
    for e,v,u,miss in [('M',32,26,56),('M',37,31,121),('H',39,33,101),('H',40,34,84),
                      ('L',37,31,17),('Q',38,32,29),('Q',39,33,17),('Q',40,34,1)]:
        row, = [z for z in rows if z[0:2]==(e,v)]
        y = row[3+(u>=27)]
        assert y==capacity(u,e)+miss and row[2]>u
        print(e,v,'to',u,'floor',y,'capacity',capacity(u,e),'miss',miss)
    return rows


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    # The two independent proof logs are native-strict-grid-cuts
    # for MID and native-strict-move for the strengthened WIDE.
    print('Required unrestricted charges',MID,WIDE)
    rows = grid()
    with (ROOT/'out/native-strict-grid.csv').open('w',encoding='ascii',newline='') as out:
        csv = writer(out,lineterminator='\n')
        csv.writerow(('level','aligned_version','version_floor',
                      'middle_shift_floor_if_smaller','wide_shift_floor_if_smaller'))
        csv.writerows(rows)


if __name__=='__main__':
    from argparse import ArgumentParser
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--cuts',action='store_true',help='Replay the two original fixed cuts')
    if parser.parse_args().cuts:
        verify_cuts()
    else:
        verify()
