"""Integer certificate for a moving split that remembers the preceding dot."""
from pathlib import Path

from argparse import ArgumentParser

import native_bands
from native_bias import check_joins
from native_carry import prepare,table
from native_cover import prices,thresholds,finish,CANDIDATE
from subprocess import check_output,run
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SPLIT = ROOT/'native_flag.txt'
BOTH = ROOT/'native_flag_middle.txt'
WIDE = ROOT/'native_flag_wide.txt'
BASE = 4*369


def check(data,path):
    with path.open(encoding='ascii') as src:
        d = int(next(src))
        assert 0<d<=10**9
        weights = [0]*(BASE+2*65536)
        for line in src:
            j,z = map(int,line.split())
            assert 0<=j<len(weights) and not weights[j] and 0<abs(z)<10**15
            weights[j] = z
    print('Nonzero flag weights',sum(w!=0 for w in weights),'divisor',d)
    lines = iter(data.splitlines())
    start,end,n,*dual = map(int,next(lines).split())
    dual = set(dual)
    assert n==len(dual)==113
    H,M = {},{}
    for j in range(57):
        for f in range(4):
            _,H[j,f] = map(int,next(lines).split())
        for k in range(1,57):
            M[j,k] = tuple(map(int,next(lines).split()))

    def add(c,i):
        if not c:
            return 0,i
        return weights[BASE+2*c+i],i if c in dual else int(c==183)

    # Retain the largest scaled potential change at each boundary.
    maximum = {}
    seen = 0
    for line in lines:
        p,c,r,x,y,k,op,*delta = map(int,line.split())
        for f in range(4):
            i,o = divmod(f,2)
            if not c and i!=o:
                continue
            head,j = add(c,i)
            first,t = add(x,o)
            last,t = add(y,t)
            if c:
                assert j==(i if op==2 else op)
            else:
                assert not x and not y
                t = j = i if op==2 else op
            g = 2*j+t
            shift = weights[4*r+g]-weights[4*p+f]+first+last-head
            key = k,f,g
            maximum[key] = max(maximum.get(key,-10**18),shift+d*delta[f])
            seen += 1
    assert seen==515810
    slack = []
    for (k,f,g),charge in maximum.items():
        for l in range(57):
            m,w = M[l,k]
            slack.append(d*(w+H[m,f]-H[l,g])-charge)
    assert min(slack)>=0
    print('Flag changes',seen,'classes',len(maximum),'checks',len(slack),'minimum slack',min(slack))


def verify(target,left,*,both=False,wide=False):
    assert not (wide and both)
    local = list(table())
    best = prices(local,wide,both=both)
    if both:
        data = prepare(local,'middle',1,1,export=True)
        path = BOTH
    elif wide:
        data = prepare(local,'wide',2,2,export=True)
        path = WIDE
    else:
        data = prepare(local)
        path = SPLIT
    check(data,path)
    check_joins(data,wide,both=both)
    if both:
        right,flags = native_bands.thresholds(target,left,255)
    else:
        right,flags = thresholds(target,left,wide)
    if wide or target==7482:
        flags.extend(['-DINDEX_CUT','-DCUT_PROGRESS'])
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'flag'
        run(['g++','-O3','-std=c++17','-DFLAG_PRICE',*flags,ROOT/'native_carry.cpp','-o',exe],check=True)
        result = check_output([exe,str(left),str(right),path,'joins',CANDIDATE],input=data,text=True)
    if both:
        return native_bands.finish(result,best,target)
    assert result.startswith('Candidate residuals 629\n') and 'Cheaper joins covered ' in result
    print(result,end='')
    return finish(target,wide,best)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('target',type=int)
    parser.add_argument('left',type=int)
    widths = parser.add_mutually_exclusive_group()
    widths.add_argument('--wide',action='store_true',help='Use wide widths on both sides')
    widths.add_argument('--both',action='store_true',help='Use middle widths on both sides')
    verify(**vars(parser.parse_args()))
