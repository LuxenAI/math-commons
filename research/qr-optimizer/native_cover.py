"""Verify all residuals on sufficiently cheap QR shifts at unrestricted lead."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_bias import check_bias,check_joins,split
from native_carry import prepare,table
from native_residue import BANDS,INF,potentials,transitions
from native_short import OPENER,start,step

ROOT = Path(__file__).resolve().parent
CANDIDATE = ROOT/'native_cover.txt'


def candidate():
    rows = [int(s) for s in CANDIDATE.read_text(encoding='ascii').splitlines()]
    assert sorted(set(rows))==rows and len(rows)==629
    assert rows[:2]==[0,OPENER]
    for u in rows:
        a,b,c = ((u>>s)&65535 for s in (0,16,32))
        assert 0<=u>>48<369 and (a or not b) and (b or not c)
    return set(rows)


def prices(local,wide,*,both=False):
    """Least score through each candidate residual inside the proposed graph."""
    states = candidate()
    raw = transitions(local,states=states)
    band = 2 if wide else 1
    a,b,_,floor,*rest = BANDS[band]
    xb = 1 if both else 2
    if both:
        assert not wide
        a,b,floor = 18,43,62129
    row,last,x,y = start(xb,band)
    opener = b*y-a*x
    nodes = [(OPENER,row,last)]
    ids = {nodes[0]:0}
    net,ends = [],[]
    for u,row,last in nodes:
        adj = []
        if not u:
            ends.append(len(net))
        else:
            for v,label,cell in raw[u]:
                nr,k,dx,dy = step(xb,band,row,last,label)
                tag = (v,nr,k)
                if tag not in ids:
                    ids[tag] = len(nodes)
                    nodes.append(tag)
                adj.append((ids[tag],dx,dy,cell))
        net.append(adj)
    assert len(ends)==1 and (len(net),sum(map(len,net)))==(1398,3310)
    h = potentials(net,ends[0],a,b)
    reverse = [[] for _ in net]
    for i,adj in enumerate(net):
        for j,x,y,c in adj:
            reverse[j].append((i,x,y,c))
    g = potentials(reverse,0,a,b)
    assert max(g)<INF and max(h)<INF and h[0]+opener==floor
    best = {}
    for (u,_,_),x,y in zip(nodes,g,h):
        best[u] = min(best.get(u,INF),x+y+opener)
    assert best.keys()==states and min(best.values())==floor
    print('Candidate graph',len(net),'priced states, minimum score',floor)
    return best


def setup(local,wide,path):
    name,band = ('wide',2) if wide else ('weights',1)
    data = prepare(local,name,2,band,export=True)
    check_bias(data,path)
    check_joins(data,wide)
    return data


def thresholds(target,left,wide):
    right,scale,trim,proved = split(target,left,wide,True)
    assert proved==target
    print('Strict cutoff',target,'scaled thresholds',scale*left,scale*right-trim,flush=True)
    flags = ['-DCOVER',f'-DPRICE_SCALE={scale}']
    if trim:
        flags.append(f'-DTRIM_RIGHT={trim}')
    return right,flags


def finish(target,wide,best):
    inside = {u for u,c in best.items() if c<target}
    floor = min(target,min(best.values()))
    print('All shifts below',target,'covered. Distinct residuals attained',len(inside))
    score = '27 Y - 11 X' if wide else '5 Y - 2 X'
    print('Unrestricted',score,'>=',floor)
    return inside


def verify(target,left,wide=False,path=None):
    if path is None:
        path = ROOT/('native_bias_wide.txt' if wide else 'native_bias.txt')
    local = list(table())
    best = prices(local,wide)
    data = setup(local,wide,path)
    right,flags = thresholds(target,left,wide)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'cover'
        run(['g++','-O3','-std=c++17',*flags,ROOT/'native_carry.cpp','-o',exe],check=True)
        result = check_output([exe,str(left),str(right),path,'joins',CANDIDATE],
                              input=data,text=True)
    assert result.startswith('Candidate residuals 629\n') and 'Cheaper joins covered ' in result
    print(result,end='')
    return finish(target,wide,best)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--target',type=int,required=True,help='Strict score cutoff')
    parser.add_argument('--left',type=int,required=True)
    parser.add_argument('--wide',action='store_true')
    parser.add_argument('--bias',type=Path)
    args = parser.parse_args()
    verify(args.target,args.left,args.wide,args.bias)
