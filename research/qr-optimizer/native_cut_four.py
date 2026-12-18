"""Check the sharp three-character prices at completed lead up to four."""
from argparse import ArgumentParser
from csv import DictReader
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_limit import table
from native_residue import potentials, transitions
from native_short import OPENER, start, step
from native_windows import payload
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
CUTOFFS = {1:7490,2:42430}


def reprice(states,band):
    """Find actual complete shifts through the candidate residuals."""
    xb,yb,a,b,cut,floor = {
        1:(2,1,2,5,7490,7263),
        2:(2,2,11,27,42430,41360),
        'middle':(1,1,18,43,63663,62129),
    }[band]
    raw = transitions(list(table()),states=states)
    row,last,x,y = start(xb,yb)
    opener = b*y-a*x
    nodes = [(OPENER,row,last)]
    ids = {nodes[0]:0}
    net = []
    ends = []
    for u,row,last in nodes:
        adj = []
        if not u:
            ends.append(len(net))
        else:
            for v,label,cell in raw[u]:
                nr,k,dx,dy = step(xb,yb,row,last,label)
                tag = (v,nr,k)
                if tag not in ids:
                    ids[tag]=len(nodes)
                    nodes.append(tag)
                adj.append((ids[tag],dx,dy,cell))
        net.append(adj)
    assert len(ends)==1
    # Shortest suffix and prefix scores on exact priced labels.
    h = potentials(net,ends[0],a,b)
    reverse = [[] for _ in net]
    for i,adj in enumerate(net):
        for j,x,y,c in adj:
            reverse[j].append((i,x,y,c))
    g = potentials(reverse,0,a,b)
    assert min(x+y for x,y in zip(g,h))==h[0]
    real = {u for (u,_,_),x,y in zip(nodes,g,h) if x+y+opener<cut}
    assert h[0]+opener==floor
    print('Repriced states',len(net),'minimum',floor,'queues attained',len(real),'of',len(states))
    assert real==states


def covered(result,band):
    log,vals = result.split('States\n')
    print(log,end='',flush=True)
    rows = [tuple(map(int,s.split())) for s in vals.splitlines()]
    assert len(set(rows))==len(rows) and (0,0,0,0,0) in rows
    peak = max(sum(bool(c) for c in row[1:]) for row in rows)
    print('Cut closure peak',peak,'states',len(rows),flush=True)
    assert peak==3
    assert all(len(row)==5 and row[4]==0 and (row[1] or not row[2])
               and (row[2] or not row[3]) for row in rows)
    assert all(0<=p<512 and all(0<=c<65536 for c in q) for p,*q in rows)
    assert len(rows)=={1:629,2:459,'middle':413}[band]
    states = {(p<<48)|(c<<32)|(b<<16)|a for p,a,b,c,_ in rows}
    reprice(states,band)
    return rows


def budgets(bands):
    with (ROOT/'out'/'native-cut'/'prices.csv').open(encoding='ascii') as file:
        cases = list(DictReader(file))
    labels = {(s['level'],int(s['aligned']),int(s['one_bit_required'])) for s in cases}
    assert len(cases)==53
    assert labels=={(level,v,0) for v in range(28,41) for level in 'LMQH'}|{('L',40,1)}
    limits = {1:[],2:[]}
    for case in cases:
        e = case['level']
        v,u,y = (int(case[k]) for k in ('aligned','best','Y'))
        x = capacity(v-1,e)+1
        assert 13*((x+44)//45)>capacity(9,e)
        assert 10<=u<v and y<=capacity(u,e)
        top = min(y-1,capacity(26,e))
        limits[1].append(5*top-2*x)
        if band_of(u)==2:
            limits[2].append(27*(y-1)-11*x)
    for band in bands:
        values = limits[band]
        print('Band',band,len(values),'comparisons, maximum budget',max(values))
        assert (len(values),max(values))=={1:(53,7486),2:(7,42134)}[band]
        assert max(values)<CUTOFFS[band]


def check(only=None):
    bands = CUTOFFS if only is None else [only]
    budgets(bands)
    data = payload(4)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'four'
        run(['g++','-std=c++17','-O3',ROOT/'native_cut_four.cpp','-o',exe],check=True)
        for band in bands:
            print('Band',band,'strict cutoff',CUTOFFS[band],flush=True)
            result = check_output([exe,str(band)],input=data,text=True)
            covered(result,band)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--band',choices=(1,2),type=int,help='1 for middle, 2 for wide')
    check(parser.parse_args().band)
