"""Shortest mixed native declared shifts at completed lead at most four."""
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from emit import render, stream
from mappings import PLAIN, reversible
from native_exact import shortest
from native_exact_check import peak
from native_limit import pages, table
from native_pair import cells
from native_short import start, step
from optimize import capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-four-short'
START = 0,(ord('±'),)
END = 0,()


def search(local,*,extended=False):
    flags = ['-DEXTEND_TO_83'] if extended else []
    edges = sorted({(p,c,r,t) for p,c,r,t,e,m,w in local})
    assert len(edges)==163141
    assert all(not r or t<65536 for p,c,r,t in edges)
    assert all(not p or t<65536 for p,c,r,t in edges)
    assert all(bool(t) or not p or not c for p,c,r,t in edges)
    payload = ''.join(f'{p} {c} {r} {t}\n' for p,c,r,t in edges)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'four'
        run(['g++','-O3','-std=c++17',*flags,ROOT/'native_four_short.cpp','-o',exe],check=True)
        return check_output([exe],text=True,input=payload)


def parse(data):
    layers = [set() for _ in range(81)]
    for line in data.splitlines():
        if not line.startswith('state '):
            print(line)
            continue
        k,*q,p = map(int,line.split()[1:])
        layers[k].add((p,tuple(c for c in q if c)))
    assert layers[0]=={START} and layers[-1]=={END}
    assert layers[35]=={(0,tuple(map(ord,q))) for q in ('窶性Α厄','瓴性Α厄')}
    assert sum(map(len,layers))==134
    return layers


def connect(layers,local):
    rules = defaultdict(list)
    for p,c,r,t,e,m,w in local:
        output = tuple(v for v in (t&65535,t>>16) if v)
        rules[p,c].append((r,output,(e,m,pages(m,w)),w))
    graph = []
    for left,right in zip(layers,layers[1:]):
        edges = defaultdict(list)
        for p,q in sorted(left):
            for r,t,label,w in rules[p,q[0] if q else 0]:
                v = r,q[1:]+t
                if v in right:
                    edges[p,q].append((v,label,w))
        graph.append(edges)
    return graph


def count(graph,labels):
    now = {START:1}
    size = 0
    for edges in graph:
        add = Counter()
        for u,n in now.items():
            moves = [v for v,label,w in edges[u]]
            if not labels:
                moves = set(moves)
            size += len(moves)
            for v in moves:
                add[v] += n
        now = add
    print('Labelled' if labels else 'Unlabelled','edges',size,'paths',now[END])
    assert (size,now[END])==((172,162162) if labels else (155,3150))


def score(graph,b):
    row,last,x,y = start(b,b)
    now = {(START,row,last):(x-y,x,y,[])}
    for edges in graph:
        after = {}
        for (u,row,last),(gain,x,y,path) in now.items():
            for v,label,w in edges[u]:
                nr,nl,dx,dy = step(b,b,row,last,label)
                key = v,nr,nl
                g = gain+dx-dy
                if key not in after or after[key][0]<g:
                    after[key] = g,x+dx,y+dy,path+[(label[0],label[1],w)]
        now = after
    gain,x,y,path = max(now.values(),key=lambda z:z[0])
    assert gain==x-y==(-639,-686,-740)[b]
    print('Band',b,'best gain',gain,'from',x,'aligned and',y,'shifted bits')
    return [(15,13,PLAIN['”'])]+path


def witness(path):
    lookup = {(8,w):chr(i) for i in range(65536)
              if (w:=reversible(chr(i))) and len(w)==2}
    lookup.update({(13,w):c for c,w in PLAIN.items()})
    rows = [(lookup[m,w],e,m,w) for e,m,w in path]
    assert len(rows)==81 and peak(rows)==4
    text = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    tape = list(cells(text,raw))
    shifted = tuple((e,m,b''.join(w for _,_,w in g))
                    for (e,m),g in groupby(path,key=lambda z:z[:2]))
    aligned = shortest(text,tape,1,aligned=True)
    assert aligned.bits==shortest(text,tape,1).bits==2091
    assert len(stream(12,shifted))==2777
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'cells.txt').write_text(''.join(f'{c} {e} {m} {w.hex()}\n' for c,e,m,w in rows),
                                 encoding='utf8')
    (OUT/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    for tag,v,parts in [('aligned',10,aligned.segments),('shifted',12,shifted)]:
        assert len(stream(v,parts))<=capacity(v,'L')
        (OUT/f'{tag}.png').write_bytes(render(text,raw,'L',v,parts))
        print(tag,v,'L passed both readers')


def verify():
    local = list(table())
    graph = connect(parse(search(local)),local)
    count(graph,False)
    count(graph,True)
    paths = [score(graph,b) for b in range(3)]
    witness(paths[1])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
