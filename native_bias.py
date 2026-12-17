"""Vary the exact split point of an unrestricted native QR shift."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_carry import certificate,prepare,prices,table

ROOT = Path(__file__).resolve().parent


def check_bias(data,path):
    # All unspecified entries stand for zero. A negative index denotes a prefix.
    bias = defaultdict(int)
    with path.open(encoding='ascii') as inp:
        den = int(next(inp))
        assert 0<den<=10**9
        for line in inp:
            t,z = map(int,line.split())
            assert t and -369<t<65536 and t not in bias and abs(z)<10**15
            bias[t] = z
    print('Queue bias',len(bias),'entries, divisor',den)

    lines = iter(data.splitlines())
    start,terminal,n,*dual = map(int,next(lines).split())
    dual = set(dual)
    assert n==len(dual)==113
    H,step = {},{}
    for j in range(57):
        for f in range(4):
            _,H[j,f] = map(int,next(lines).split())
        for k in range(1,57):
            step[j,k] = tuple(map(int,next(lines).split()))

    def flag(c,o):
        return o if not c or c in dual else int(c==183)

    # Each concrete reverse increment is at least the minimum over all
    # 57 possible suffix labels, including the empty terminal suffix.
    minimum = {}
    count = 0
    slack = 10**30
    for line in lines:
        p,c,r,x,y,k,op,*delta = map(int,line.split())
        change = bias[-r]+bias[x]+bias[y]-bias[-p]-bias[c]
        for f in range(4):
            i,o = divmod(f,2)
            if not c and i!=o:
                continue
            j = i if op==2 else op
            t = flag(y,flag(x,o)) if c else j
            g = 2*j+t
            if (k,f,g) not in minimum:
                costs = []
                for s in range(57):
                    new,w = step[s,k]
                    costs.append(w+H[new,f]-H[s,g])
                minimum[k,f,g] = min(costs)
            w = minimum[k,f,g]-delta[f]
            assert w>=0 and change<=den*w
            slack = min(slack,den*w-change)
            count += 1
    assert count==4*128960-2*15 and slack>=0
    print('Reverse checks',count,'times 57 suffix labels, minimum slack',slack,flush=True)


def inputs(wide=False):
    name,band = ('wide',2) if wide else ('weights',1)
    path = ROOT/('native_bias_wide.txt' if wide else 'native_bias.txt')
    data = prepare(list(table()),name,2,band,export=True)
    check_bias(data,path)
    return data,path


def check_joins(data,wide,*,both=False):
    name,band = ('wide',2) if wide else ('weights',1)
    xb = 1 if both else 2
    if both:
        assert not wide
        name = 'middle'
    a,b,_,labels,_ = certificate(name,xb,band)
    join,_ = prices(a,b,xb,band)
    keys = [None]+sorted({k for k,_,_ in labels})
    lines = iter(data.splitlines())
    next(lines)
    price = {}
    for k in keys:
        for _ in range(4):
            next(lines)
        for t in keys[1:]:
            _,price[k,t] = map(int,next(lines).split())
    for k in keys[1:]:
        assert join(k,None)==0
        for t in keys[1:]:
            assert join(k,t)==price[None,t]-price[k,t]
    print('Verified join rebates',56*57)


def split(target,left,wide=False,exact=False):
    scale,unit = (4671,27) if wide else (4440,5)
    total = (target+unit-1)//unit
    right = total-left
    assert 100<left<10000 and 110<right<10000
    assert scale%unit==0
    trim = (unit*total-target)*(scale//unit) if exact else 0
    proved = target if exact else unit*total
    assert 0<=trim<scale and (left+right)*scale-trim==proved*(scale//unit)
    return right,scale,trim,proved


def verify(target,left,wide=False,joins=False,exact=False):
    right,scale,trim,proved = split(target,left,wide,exact)
    data,path = inputs(wide)
    if joins:
        check_joins(data,wide)
    print('Split',left,right,'at scale',scale,flush=True)
    options = []
    if trim:
        options.append(f'-DTRIM_RIGHT={trim}')
        print('Exact reverse threshold',scale*right-trim,flush=True)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'carry'
        run(['g++','-O3','-std=c++17',f'-DPRICE_SCALE={scale}',*options,
             ROOT/'native_carry.cpp','-o',exe],check=True)
        extra = ['joins'] if joins else []
        result = check_output([exe,str(left),str(right),path,*extra],input=data,text=True)
    print(result,end='')
    score = '27 Y - 11 X' if wide else '5 Y - 2 X'
    label = 'All joins verified.' if joins else 'Disjoint residuals.'
    print(label,score,'>=',proved)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--target',type=int,default=6800)
    parser.add_argument('--left',type=int,default=593)
    parser.add_argument('--wide',action='store_true')
    parser.add_argument('--joins',action='store_true',help='Check short crossings by exact label')
    parser.add_argument('--exact',action='store_true',help='Use the exact target without rounding up')
    args = parser.parse_args()
    verify(args.target,args.left,args.wide,args.joins,args.exact)
