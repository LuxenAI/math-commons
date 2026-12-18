"""Recover and price the entire equality graph for peak-four length."""
from collections import Counter
import ctypes as ct
from math import prod
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from core_bits import Edges
from core_encode import shortest_layouts, solve
from core_order import shortest
from core_triple_curve import audit
from core_triple_length import search
from core_triple_price import END, START, choices, minimum, state
from emit import render
from optimize import capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-four-price'


def recover(g,length):
    assert length in (72,76)
    arcs = [set() for _ in range(length)]
    Report = ct.CFUNCTYPE(None,*([ct.c_uint32]*7))
    errors = []

    @Report
    def report(i,a,b,c,d,e,f):
        try:
            arcs[i].add((state(a,b,c),state(d,e,f)))
        except BaseException as exc:
            errors.append(exc)

    with TemporaryDirectory() as tmp:
        so = Path(tmp)/'trace.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',
             str(ROOT/'core_four_price.cpp'),'-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        lib.callback.argtypes = [Report]
        lib.callback.restype = None
        lib.callback(report)
        result = search(SimpleNamespace(length=lib.all_cuts),g,length-35,35,4,False,bytes_only=True)
    if errors:
        raise errors[0]
    assert result==(length,2 if length==72 else 3)
    return arcs


def bridge(g):
    arcs = recover(g,72)
    assert sum(map(len,arcs))==147 and all(arcs)
    assert {t for s,t in arcs[36]}=={s for s,t in arcs[37]}=={(0,b'','雯‘惟',0)}
    print('One meeting at 37 + 35, queue 雯‘惟, 147 layered edges')
    return [{(s,t):choices(g,s,t) for s,t in sorted(layer)} for layer in arcs]


def layouts(basic,edges):
    assert all(e!=20 for words in edges[0].values() for _,e,_,_ in words)
    rows = [(START,tuple((word,) for word in basic[:9]),False)]
    for layer in edges:
        rows = [(t,path+(tuple(words),),peak or len(t[2])==4)
                for u,path,peak in rows for (s,t),words in layer.items() if s==u]
    assert len(rows)==3150
    result = {}
    for end,bridge_words,peak in rows:
        assert end==END and peak
        path = bridge_words+tuple((word,) for word in basic[-3:])
        assert all(len({w[0] for w in v})==1 for v in path)
        text = ''.join(row[0][0] for row in path)
        assert len(text)==84 and text not in result
        result[text] = path
    assert result==shortest_layouts(4)
    counts = Counter(sum(min(len(w[-1]) for w in v) for v in path) for path in result.values())
    assert min(counts)==159
    labels = sum(prod(len(v) for v in row) for row in result.values())
    assert labels==18874437476544
    print('3,150 paths, distinct texts and',labels,'Kanji-marked label combinations')
    print('Minimum bytes by text',sorted(counts.items()))


def prices(basic,edges):
    results = [minimum(edges,basic,b) for b in range(3)]
    assert [x for x,p in results]==[2578,2760,2870]
    assert results[0][1]==results[2][1]
    size,small = minimum(edges,basic,1,raw_first=True)
    assert size==159
    print('Minimum bytes',size,'and bit minima 2578, 2760, 2870')
    OUT.mkdir(exist_ok=True,parents=True)
    examples = [('outer',results[0][1],164,(2578,2764,2870)),
                ('middle',results[1][1],168,(2598,2760,2874)),
                ('short',small,159,(2604,2802,2904))]
    for name,path,n,expected in examples:
        text,raw,segs,costs = audit(path,peak=4)
        assert len(raw)==n and costs==expected
        assert tuple(solve(text,raw,b).bits for b in range(3))==costs
        (OUT/f'{name}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        (OUT/f'{name}.segments').write_text(
            ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs),encoding='utf8')
        print(name,'bytes',n,'prices',costs)
        for level,v in zip('LMQH',(12,14,17,20),strict=True):
            assert capacity(9,level)<results[0][0]
            assert capacity(v-1,level)<results[1][0]<=costs[1]<=capacity(v,level)
            (OUT/f'{name}-{level}.png').write_bytes(render(text,raw,level,v,segs))
    print('All twelve images verified. Minimum versions 12-L, 14-M, 17-Q, 20-H.')


def verify():
    g = Edges()
    basic = shortest(g.graph,True)
    edges = bridge(g)
    layouts(basic,edges)
    prices(basic,edges)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
