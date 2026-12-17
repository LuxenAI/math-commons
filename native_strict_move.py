"""Moving cut for the wide strict charge at unrestricted completed lead."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_run_grid import ceil
from native_strict import WEIGHTS, SCALE, EXTRA, certificate, local, trim
from optimize import capacity

ROOT = Path(__file__).resolve().parent
MOVE = ROOT/'native_strict_move.txt'
MARKS = ROOT/'native_strict_markers.txt'
RADIUS,DEPTH = 365000,12


def charge(i,j):
    if not i or not j:
        return 0
    same = i%2==j%2
    change = i//2!=j//2
    return SCALE*(91*same+301*change+(501 if i%2 else 401)*(same and change))


def check(rows):
    old = certificate(rows)
    with WEIGHTS.open(encoding='ascii') as inp:
        scale,extra,n,m = map(int,next(inp).split())
        v = dict(tuple(map(int,next(inp).split())) for _ in range(n))
        L,H = {},{0:0}
        for _ in range(m):
            k,x,y = map(int,next(inp).split())
            L[k],H[k] = x,y
    with MOVE.open(encoding='ascii') as inp:
        divisor = int(next(inp))
        raw = [tuple(map(int,line.split())) for line in inp]
    u = {0:0,**dict(raw)}
    assert len(raw)==8743 and len(u)==8744 and u.keys()==v.keys()
    assert 0<divisor<=10**7 and all(abs(w)<10**11 for w in u.values())
    marked = list(map(int,MARKS.read_text(encoding='ascii').splitlines()))
    assert len(marked)==len(set(marked))==3850 and 177 not in marked
    assert all(0<c<65536 and c in v for c in marked)
    assert min(L[i]+charge(i,j)-H[j] for i in L for j in H)>=0
    left = {i:min(charge(j,i)+L[j]-L[i] for j in L) for i in L}
    right = {i:min(charge(i,j)+H[i]-H[j] for j in H) for i in L}
    least = 10**20
    for p,c,r,x,y,e,m in rows:
        # Per-edge change of each potential in the original forward order.
        k = 2*e+(m==13)
        z = v[-r]+v[x]+v[y]-v[-p]-v[c]
        delta = u[-r]+u[x]+u[y]-u[-p]-u[c]
        assert min(left[k],right[k])+extra>=z
        least = min(least,divisor*(right[k]+extra-z)-delta)
    assert least>=0
    base = old+43*scale
    assert base==301*scale-v[177]-L[31]==30973
    print('Wide checks',len(rows),'rules times',len(H),'suffix labels, integer slack',least)
    print('Moving cut divisor',divisor,'marked scalars',len(marked),
          'radius',RADIUS,'depth',DEPTH,flush=True)
    return base


def verify(left,right):
    assert 0<left<65535 and 0<right<65535
    assert RADIUS<SCALE*min(left,right)
    rows = trim(list(local()))
    base = check(rows)
    data = ''.join(' '.join(map(str,row))+'\n' for row in rows)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'strict'
        run(['g++','-std=c++17','-O3','-DSTRICT_WIDE','-DSTRICT_MOVE',
             ROOT/'native_strict.cpp','-o',exe],check=True)
        log = check_output([exe,str(left),str(right),WEIGHTS,MOVE,MARKS],input=data,text=True)
    assert log.endswith(f'total {(left+right)*SCALE}\n')
    print(log,end='')
    n = capacity(40,'L')//13
    bound = left+right+ceil(base-EXTRA*(n-1),SCALE)
    assert n==1819 and bound==left+right+292
    print('Wide charge at least',bound,'through',n,'cells')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('left',type=int)
    parser.add_argument('right',type=int)
    verify(**vars(parser.parse_args()))
