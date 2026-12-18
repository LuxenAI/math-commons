"""Complete peak-four strict shifts through 86 cells and price each width."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_four_short import END,START,connect
from native_short import start,step
from native_strict import trim
from native_strict_repeats import OUT,strict

DIGEST = 'a08e68ec692e4bb8d8544b27d2217975710f004ae840c61b62a07e5d9c29c8b7'
GAINS = [
    (-639,-611,-428,-400,-372,-345),
    (-686,-656,-454,-424,-394,-364),
    (-740,-708,-492,-460,-428,-396),
]


def search(rows):
    live = trim([(p,c,r,x,y,e,m) for p,c,r,x,y,(_,e,m,_) in rows])
    edges = sorted({(p,c,r,x,y,m) for p,c,r,x,y,e,m in live})
    assert len(edges)==127595
    raw = ''.join(f'{p} {c} {r} {x+(y<<16)}\n' for p,c,r,x,y,m in edges)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'four86'
        source = Path(__file__).with_name('native_four_short.cpp')
        run(['g++','-std=c++17','-O3','-DSTRICT_TO_86',source,'-o',exe],check=True)
        return check_output([exe],input=raw.encode('ascii'))


def recover(data,rows):
    assert sha256(data).hexdigest()==DIGEST
    layers = [set() for _ in range(86)]
    for line in data.decode('ascii').splitlines():
        if not line.startswith('state '):
            print(line)
            continue
        k,*q,p = map(int,line.split()[1:])
        layers[k].add((p,tuple(x for x in q if x)))
    assert START in layers[0] and all(END in layer for layer in layers[-6:])
    assert len(layers[40])==36 and sum(map(len,layers))==2760
    local = [(p,c,r,x+(y<<16),e,m,w) for p,c,r,x,y,(_,e,m,w) in rows]
    graph = connect(layers,local)
    assert sum(len(row) for edges in graph for row in edges.values())==5010
    print('Layer-residual pairs',sum(map(len,layers)),'edges',5010)
    return graph


def count(graph,labels):
    now = {(START,False):1}
    totals = []
    for edges in graph:
        more = Counter()
        for (q,hit),n in now.items():
            moves = [v for v,e,w in edges[q]]
            if not labels:
                moves = set(moves)
            for v in moves:
                more[v,hit or len(v[1])==4] += n
        now = more
        totals.append(now[END,True])
    assert not any(totals[:-6])
    print('Labelled paths' if labels else 'Residual paths',*totals[-6:])
    return tuple(totals[-6:])


def score(graph,band):
    row,last,x,y = start(band,band)
    now = {(START,False,row,last):x-y}
    gains = []
    for edges in graph:
        after = {}
        for (u,hit,row,last),price in now.items():
            for v,label,w in edges[u]:
                nr,nl,dx,dy = step(band,band,row,last,label)
                key = v,hit or len(v[1])==4,nr,nl
                after[key] = max(price+dx-dy,after.get(key,-10**9))
        now = after
        gains.append(max((p for (q,h,_,_),p in now.items() if h and q==END),default=None))
    assert all(p is None for p in gains[:-6])
    print('Band',band,'maximum gains',*gains[-6:])
    return tuple(gains[-6:])


def verify(replay,folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = list(strict())
    folder.mkdir(exist_ok=True,parents=True)
    path = folder/'native-strict-four86.txt'
    data = path.read_bytes() if replay else search(rows)
    graph = recover(data,rows)
    assert count(graph,False)==(3150,66675,905660,9269470,79110430,587177010)
    assert count(graph,True)==(162162,5983848,130766508,2113341822,27998146932,320220556174)
    for b in range(3):
        assert score(graph,b)==GAINS[b] and max(GAINS[b])<0
    if not replay:
        path.write_bytes(data)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=OUT)
    parser.add_argument('--replay',action='store_true',help='Reuse the verified product cover')
    verify(**vars(parser.parse_args()))
