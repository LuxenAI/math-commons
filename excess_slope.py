"""A lower bound for arbitrary lengths that charges extra Byte bytes."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cases import cycle
from implicit_prices import FLOOR
from larger import tables
from mappings import CODECS
from optimize import capacity, certify, solve

OUT = Path('out/excess-slope')


def lower(x,t,slope=12):
    if x<1 or t<0 or slope not in (8,12):
        raise ValueError
    return 2*((x+7)//8)+115+(slope//4)*(t-1)


def copyable(slope):
    # For Y>=360 use 8 ceil(X/8)<=X+7, X<=8Y/5 and t<=3Y/32.
    assert (4*160-8*32-15*slope)*360 >= 160*(460-slope+7)
    largest = 0
    for y in range(1,360):
        for t in range(3*y//32+1):
            x = y
            for n in range(1,y//20+1):
                for k in range(n-1,n+2):
                    # n Shift JIS groups, k Hanzi groups. A non-singleton
                    # H group can require the full 12-bit copy overhead.
                    spare = y-20*n-29*k-8*t-8*max(0,t-n)
                    if spare<0:
                        continue
                    x = max(x,y+12*n+11*k+min(k,spare//13))
            if lower(x,t,slope)>y:
                largest = max(largest,x)
    assert largest <= 266
    print('Copyable relaxation, largest X escaping the test',largest)


def implicit(slope):
    # Implicit plans with t>0 have at least a Byte opening as
    # well as a Hanzi opening and cell. The remaining branch t=0
    # already has the stronger constant from IMPLICIT_PRICES.md.
    assert FLOOR == 800
    intercept = 460-slope
    assert FLOOR>=intercept and 24>slope
    cut = 4*(16+12)+12
    n = (FLOOR-cut)//24
    assert all(max(FLOOR,cut+24*t) >= intercept+slope*t for t in range(1,n+2))
    print('Implicit checks through',n+1,'then increasing by',24-slope)


def declared(folder,slope):
    table, index, exe = (folder/n for n in ('rules','reverse','search'))
    tables(table)
    write_index(index)
    run(['g++','-std=c++20','-D_GLIBCXX_ASSERTIONS','-O3',f'-DQR_SLOPE={slope}',
         'sweep.cpp','-o',exe],check=True)
    cap = 460-slope-4
    with table.open() as source:
        rows = check_output([exe,'fold',str(cap),index],stdin=source,text=True).splitlines()
    for direction,line in zip((1,-1),rows,strict=True):
        tag,r,n,count = line.split()
        assert tag=='states' and int(r)==direction and int(n)>0 and int(count)==0
        expected = {8:(993601,1591609),12:(51622942,54857599)}
        assert int(n)==expected[slope][direction<0]
        print('Slope',slope,'score ceiling',cap,'direction',r,'visits',n,'no contact')


def verify_examples(slope):
    OUT.mkdir(exist_ok=True,parents=True)
    for n in (32,33,34,35,58):
        text,z = cycle(n)
        x,y = [solve(text,z,0,f) for f in (False,True)]
        assert any(a==30 and m==13 and b'\xa1\xa4' in data for a,m,data in y.segments)
        t = sum(len(data)-len(data.decode(CODECS[a])) for a,m,data in y.segments if m==4)
        assert t==1 and y.bits==8*n+113==lower(x.bits,t,slope) and x.bits==32*n-8
        for flag,plan,label in ((False,x,'strict'),(True,y,'expanded')):
            v,p,png = certify(text,z,'L',flag)
            assert v<=9 and p.bits==plan.bits
            (OUT/f'{n}-{label}.png').write_bytes(png)
        print('Equality at t=1',n,'scalars',x.bits,'to',y.bits,'both readers L',flush=True)
    for level in 'LMQH':
        x=capacity(9,level)+1
        print('Version 10',level,'slope lower bounds on Y for t=1,5,10,15,20',
              *(lower(x,t,slope) for t in (1,5,10,15,20)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli = ArgumentParser()
    cli.add_argument('--slope',type=int,choices=(8,12),default=12)
    slope = cli.parse_args().slope
    copyable(slope)
    implicit(slope)
    verify_examples(slope)
    with TemporaryDirectory() as tmp:
        declared(Path(tmp),slope)
