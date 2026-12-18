"""Minimum length of a native boundary shift without a lead restriction."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from core_native_shift import graph
from emit import render, stream
from itertools import groupby
from native_pair import cells
from queue_cost import read
from mappings import PLAIN, reversible
from native_exact_check import peak, sample

ROOT = Path(__file__).resolve().parent


def allrules():
    auto = set(PLAIN.items()) | {(chr(i),w) for i in range(65536)
                                if (w:=reversible(chr(i))) and len(w)==2}
    assert len(auto)==13989
    return sorted({tuple(map(int,line.split()[:4])) for line in graph(auto).splitlines()})


def trim(edges):
    # Project the entire queue onto possible individual symbols. Both
    # directions keep the empty marker for a missing character.
    while True:
        before = len(edges)
        chars,prefixes = {0},{0}
        while True:
            size = len(chars)+len(prefixes)
            for p,c,r,t in edges:
                if r in prefixes and t&65535 in chars and t>>16 in chars:
                    prefixes.add(p)
                    chars.add(c)
            if size==len(chars)+len(prefixes):
                break
        edges = [(p,c,r,t) for p,c,r,t in edges
                 if r in prefixes and t&65535 in chars and t>>16 in chars]
        chars,prefixes = {0,ord('±')},{0}
        while True:
            size = len(chars)+len(prefixes)
            for p,c,r,t in edges:
                if p in prefixes and c in chars:
                    prefixes.add(r)
                    chars.add(t&65535)
                    chars.add(t>>16)
            if size==len(chars)+len(prefixes):
                break
        edges = [(p,c,r,t) for p,c,r,t in edges if p in prefixes and c in chars]
        if before==len(edges):
            break
    assert (len(chars),len(prefixes),len(edges))==(8444,365,125637)
    print('Live symbols, prefixes, rules',len(chars)-1,len(prefixes),len(edges))
    return edges


def verify():
    edges = trim(allrules())
    data = ''.join(f'{p} {c} {r} {t}\n' for p,c,r,t in edges)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'minimum'
        run(['g++','-std=c++17','-O3',ROOT/'native_minimum.cpp','-o',exe],check=True)
        result = check_output([exe],text=True,input=data)
        assert result.endswith(' matches 0\n')
        print(result,end='')
    witness()


def witness():
    text,raw,rows = sample('shift')
    assert len(text)==67 and len(raw)==134 and peak(rows)==2
    assert list(cells(text,raw))==[(m,c,w) for c,e,m,w in rows]
    q,p = '',b''
    for i,(c,e,m,w) in enumerate(rows,1):
        assert not p or e==26
        t,p = read(e,p,w)
        assert (q+t).startswith(c)
        q = (q+t)[1:]
        assert bool(q or p)==(i<67)
    plan = [(e,m,b''.join(z[3] for z in run))
            for (e,m),run in groupby(rows,key=lambda z:z[1:3])]
    assert len(stream(11,plan))==2295
    output = ROOT/'out'/'native-minimum'
    output.mkdir(exist_ok=True,parents=True)
    (output/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (output/'shifted.png').write_bytes(render(text,raw,'L',11,plan))
    print('Attained in 67 cells, 134 bytes, peak 2. Both readers passed at 11-L.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
