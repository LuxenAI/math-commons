"""Test whether every sufficiently cheap length-and-gain shift stays at lead three."""
from argparse import ArgumentParser
from io import StringIO
from itertools import groupby
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from emit import stream
from native_carry import certificate,prepare,prices,table
from native_dot import advance
from native_exact import shortest
from native_pair import cells
from native_flag import check
from native_short import FIRST
from optimize import capacity

ROOT = Path(__file__).resolve().parent
BIAS = ROOT/'native_gain_weights.txt'
SCALE = 4440


def extra(s,k):
    """Increment in 86 times the aligned merge count plus 12 per Kanji run."""
    if s and (s[1]==20)==(k[1]==20) and (s[1]==k[1] or 31 in (s[1],k[1])):
        return 86
    return 12*(k[1]==20)


def charge(s,k):
    """Direct increment in 25n + Y − X at middle widths."""
    e,p = k
    kanji = p==20
    header = 14 if kanji else 18
    new = not s or s[0]!=e
    switch = not s or (s[1]==20)!=kanji
    merge = not switch and (s[1]==p or 31 in (s[1],p))
    return 25+12*new+header*(new or switch)-(12+header)*(not merge)


def convert(data):
    a,b,_,labels,_ = certificate('weights',2,1)
    assert (a,b)==(1776,4440)
    keys = [None]+sorted({k for k,_,_ in labels})
    assert len(keys)==57
    join,extend = prices(a,b,2,1)
    inp,out = StringIO(data),StringIO()
    out.write(next(inp))
    w = {}
    for s in keys:
        for _ in range(4):
            out.write(next(inp))
        for k in keys[1:]:
            t,z = map(int,next(inp).split())
            assert (keys[t],z)==extend(s,k)
            w[s,k] = z+888*extra(s,k)
            assert w[s,k]==SCALE*charge(s,k)
            print(t,w[s,k],file=out)
    assert extra(None,(15,31))==0
    for s in keys[1:]:
        for k in keys[1:]:
            rebate = w[None,k]-w[s,k]
            assert rebate==w[None,s]-w[k,s]
            assert join(s,k)-rebate in (0,74*888,86*888)
    print('Verified increments',len(w),'and symmetric joins',56**2)
    out.write(inp.read())
    return out.getvalue()


def witness():
    rows = []
    text = (ROOT/'native_gain_witness.txt').read_text(encoding='utf8')
    for line in text.splitlines():
        c,e,m,w = line.split()
        rows.append((c,int(e),int(m),bytes.fromhex(w)))
    assert len(rows)==89 and advance(rows)==('',3)
    t = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    seq = list(cells(t,raw))
    assert seq==[(m,c,w) for c,e,m,w in rows]
    segments = [(e,m,b''.join(z[3] for z in g))
                for (e,m),g in groupby(rows,key=lambda r:r[1:3])]
    x = shortest(t,seq,1,aligned=True).bits
    y = len(stream(12,segments))
    assert y==shortest(t,seq,1,aligned=False).bits
    assert (x,y,25*len(rows)+y-x)==(2997,2739,1967)
    assert capacity(11,'L')<y<=capacity(12,'L')<x<=capacity(13,'L')
    print('Witness 89 cells, peak 3, aligned 13-L 2997, shifted 12-L 2739, B 1967')


def conclusion(target):
    assert 43*83<=min(capacity(26,e) for e in 'LMQH')
    for e,n,v,u,x,y in FIRST:
        assert y<=capacity(u,e)<x and u+1==v
        assert 25*n+y-x<=25*n-2
        cells = min(n-1,(target+1)//25)
        print('Level',e,'no reductions through',cells,'cells, achieved at',n)


def run_search(data,path,target,left):
    right = target-left
    assert min(left,right)>256
    check(data,path)
    print('Strict B cutoff',target,'left',left,'right',right,flush=True)
    flags = ['-DFLAG_PRICE','-DCOVER','-DINDEX_CUT','-DCUT_PROGRESS','-DGAIN_COVER',f'-DPRICE_SCALE={SCALE}']
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'gain'
        run(['g++','-O3','-std=c++17',*flags,ROOT/'native_carry.cpp','-o',exe],check=True)
        result = check_output([exe,str(left),str(right),path,'joins'],text=True,input=data)
    assert result.startswith('Mark any lead above three\n')
    assert 'Cheaper joins covered ' in result
    print(result,end='')
    contacts, = [line for line in result.splitlines() if line.startswith('Short comparisons ')]
    fields = contacts.split()
    floor = target
    if int(fields[2]):
        assert fields[3]=='minimum' and fields[5]=='threshold'
        assert int(fields[6])==SCALE*target
        floor = min(floor,(int(fields[4])+SCALE-1)//SCALE)
    assert floor<=1967
    print('Unrestricted B lower bound',floor)
    print('All shifts below',target,'stay at lead three or less')
    conclusion(target)


def verify(target,left):
    witness()
    data = convert(prepare(list(table())))
    run_search(data,BIAS,target,left)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('target',type=int)
    parser.add_argument('left',type=int)
    verify(**vars(parser.parse_args()))
