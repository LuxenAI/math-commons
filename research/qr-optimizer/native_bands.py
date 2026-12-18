"""Test the 43Y − 18X prices at unrestricted lead for aligned versions 1–27."""
from argparse import ArgumentParser
from csv import DictReader
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_bias import check_bias,check_joins
from native_carry import prepare,table
from native_cover import CANDIDATE,prices
from native_middle import FLOOR,OUT
from optimize import capacity

ROOT = Path(__file__).resolve().parent
BIAS = ROOT/'native_bias_middle.txt'
SCALE = 6364
VERSIONS,EXACT = 62823,63663


def budgets():
    with (OUT/'prices.csv').open(encoding='ascii') as f:
        rows = list(DictReader(f))
    keys = {(int(r['aligned']),r['level']) for r in rows}
    assert len(rows)==108 and keys=={(v,e) for v in range(1,28) for e in 'LMQH'}
    z = max(capacity(9,e) for e in 'LMQH')
    assert 25*z+129*(z//25)==55946<FLOOR
    versions,exact = [],[]
    for r in rows:
        v,u,y = (int(r[k]) for k in ('aligned','best','Y'))
        e = r['level']
        assert 1<=u<=v and y<=capacity(u,e)
        if v<10:
            assert u==v
            continue
        assert 10<=u<=26
        x = capacity(v-1,e)+1
        exact.append((43*(y-1)-18*x,v,e))
        if u>10:
            top = min(y-1,capacity(u-1,e))
            versions.append((43*top-18*x,v,e))
    assert len(versions)==68 and max(versions)==(VERSIONS-1,22,'Q')
    assert len(exact)==72 and max(exact)==(EXACT-1,13,'L')
    print('108 starts, maximum narrow score 55946')
    print('Maximum budgets for smaller versions and fewer bits',max(versions)[0],max(exact)[0])
    return versions,exact


def thresholds(target,left,radius):
    total = (target+42)//43
    right = total-left
    trim = (43*total-target)*148
    assert 0<=trim<SCALE and (left+right)*SCALE-trim==target*148
    assert 0<radius<min(left,right-1)<10000
    flags = ['-DCOVER',f'-DPRICE_SCALE={SCALE}',f'-DCUT_RADIUS={radius}']
    if trim:
        flags.append(f'-DTRIM_RIGHT={trim}')
    print('Strict cutoff',target,'scaled thresholds',SCALE*left,SCALE*right-trim,
          'clip',radius,flush=True)
    return right,flags


def inputs(path):
    local = list(table())
    best = prices(local,False,both=True)
    assert min(best.values())==FLOOR
    data = prepare(local,'middle',1,1,export=True)
    check_bias(data,path)
    check_joins(data,False,both=True)
    return data,best


def finish(result,best,target):
    assert result.startswith('Candidate residuals 629\n') and 'Cheaper joins covered ' in result
    print(result,end='')
    print('Residuals attained below cutoff',sum(x<target for x in best.values()))
    print('Unrestricted 43 Y - 18 X >=',min(FLOOR,target))
    version,exact = budgets()
    if target>=FLOOR:
        print('Verified version minima',108-sum(y>=target for y,_,_ in version))
        print('Verified bit minima',108-sum(y>=target for y,_,_ in exact))


def verify(target,left,radius,path):
    data,best = inputs(path)
    right,flags = thresholds(target,left,radius)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'cover'
        run(['g++','-O3','-std=c++17',*flags,ROOT/'native_carry.cpp','-o',exe],check=True)
        result = check_output([exe,str(left),str(right),path,'joins',CANDIDATE],
                              input=data,text=True)
    finish(result,best,target)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--target',type=int,required=True)
    parser.add_argument('--left',type=int,required=True)
    parser.add_argument('--radius',type=int,default=255)
    parser.add_argument('--bias',type=Path,default=BIAS)
    args = parser.parse_args()
    verify(args.target,args.left,args.radius,args.bias)
