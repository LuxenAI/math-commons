"""Unrestricted reader lead on the strict declared native alphabet."""
from fractions import Fraction
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_costcuts import BOUND, local
from native_run_grid import ceil, minimum
from optimize import capacity

ROOT = Path(__file__).resolve().parent
WEIGHTS = ROOT/'native_strict_weights.txt'
SCALE, EXTRA = 100, 1
LEFT, RIGHT = 5810, 7070


def trim(rows):
    """Project onto sets of live symbols and prefixes, in both directions."""
    assert len(rows)==167358
    while True:
        before = len(rows)
        for reverse in (False,True):
            chars = {0} if reverse else {0,177}
            prefixes = {0}
            while True:
                size = len(chars)+len(prefixes)
                for p,c,r,x,y,e,m in rows:
                    if reverse:
                        if r in prefixes and x in chars and y in chars:
                            prefixes.add(p)
                            chars.add(c)
                    elif p in prefixes and c in chars:
                        prefixes.add(r)
                        chars.update((x,y))
                if size==len(chars)+len(prefixes):
                    break
            rows = [z for z in rows if z[0] in prefixes and z[1] in chars
                    and z[2] in prefixes and z[3] in chars and z[4] in chars]
        if len(rows)==before:
            break
    assert (len(rows),len(chars),len(prefixes))==(128358,8380,365)
    print('Retained rules, nonzero scalars, prefix states',len(rows),len(chars)-1,len(prefixes))
    return rows


def charge(a,b):
    if not a or not b:
        return 0
    same = a%2==b%2
    change = a//2!=b//2
    return SCALE*(91*same+258*change+(387 if a%2 else 301)*(same and change))


def certificate(rows):
    with WEIGHTS.open() as inp:
        scale,extra,n,m = map(int,next(inp).split())
        assert (scale,extra,n,m)==(SCALE,EXTRA,8744,37)
        values = dict(tuple(map(int,next(inp).split())) for _ in range(n))
        f,h = {},{}
        for _ in range(m):
            k,v,w = map(int,next(inp).split())
            f[k],h[k] = v,w
        assert not inp.read().strip()
    assert len(values)==n and len(f)==m and values[0]==0
    assert min(f.values())==0
    assert all(h[k]==min(v+charge(i,k) for i,v in f.items()) for k in f)
    largest = {}
    for p,c,r,x,y,e,mode in rows:
        k = 2*e+(mode==13)
        d = values[-r]-values[-p]+values[x]+values[y]-values[c]
        largest[k] = max(d,largest.get(k,d))
    assert largest.keys()==f.keys()
    low = min(charge(i,k)+f[i]-f[k]+EXTRA-d
              for i in f for k,d in largest.items())
    h[0] = 0
    back = min(charge(k,j)+h[k]-h[j]+EXTRA-d
               for j in h for k,d in largest.items())
    assert min(low,back)>=0
    base = SCALE*258-values[177]-f[31]
    assert base==26673
    print('Labels, minimum forward and reverse increments, opener offset',m,low,back,base)
    return base


def grid(bound):
    old = new = six = 0
    for level in 'LMQH':
        hits = []
        for v in range(2,41):
            x = capacity(v-1,level)+1
            a = 43 if v>27 else 41 if v>10 else 39
            for u in range(1,v):
                y = capacity(u,level)
                b = 31 if u>=27 else 29 if u>=10 else 27
                aa,bb = max(a,41),max(b,29)
                yy = y+3*(y//25) if u<10 else y
                if 7*(aa*yy-bb*x)<(aa-bb)*(BOUND+14) or minimum(x,a,b)>y:
                    continue
                old += 1
                need = minimum(x,a,b,bound)
                if need>y:
                    print('Excluded',level,v,'to',u,'aligned minimum',x,
                          'needs',need,'capacity',y,'short by',need-y)
                    continue
                new += 1
                hits.append((1-Fraction(4*u+17,4*v+17)**2,v,u))
        drops = sorted((v,u) for _,v,u in hits if v-u>=6)
        assert all(v-u==6 for v,u in drops)
        six += len(drops)
        print(level,len(hits),'survivors, area ceiling',max(hits),'six-version pairs',drops)
    assert (old,new,six)==(406,395,16)
    print('Previous and new counts',old,new,'six-version pairs',six)


def verify():
    rows = trim(list(local()))
    base = certificate(rows)
    data = ''.join(' '.join(map(str,row))+'\n' for row in rows)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'strict'
        run(['g++','-std=c++17','-O3',ROOT/'native_strict.cpp','-o',exe],check=True)
        result = check_output([exe,str(LEFT),str(RIGHT),WEIGHTS],input=data,text=True)
    assert result.endswith(f'total {(LEFT+RIGHT)*SCALE}\n')
    print(result,end='')
    n = capacity(40,'L')//13
    bound = LEFT+RIGHT+ceil(base-EXTRA*(n-1),SCALE)
    assert n==1819 and bound==13129
    print('D at least',bound,'through',n,'cells')
    grid(bound)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
