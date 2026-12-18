"""Exact bit minima for every uncopyable word through the 20-H budget."""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from core_bits import Edges, Supply, U, H, Move, unpack, payload, mode
from core_floor import copyable, FIRST
from core_spine_two import LAST
from core_triple_length import explicit_pairs
from optimize import HEADER, AN, capacity

ROOT = Path(__file__).resolve().parent
# A target is one JS scalar with its prescribed bytes, in any mode or page.
# Each column is the true minimum across all permitted inputs and lengths.
OPTIMA = {
    ('∥','8161'):(1517,1617,1685),
    ('魲','eee3'):(2331,2487,2586),
    ('€','a2e3'):(2553,2720,2830),
    ('埈','fa99'):(2621,2784,2898),
    ('鄧','ee9d'):(2654,2847,2959),
    ('髙','eee0'):(2723,2868,2980),
    ('㎝','8770'):(2700,2897,3013),
    ('薰','ee82'):(2827,3005,3131),
    ('蕓','fb9a'):(2863,3023,3135),
    ('嶸','ed98'):(2842,3075,3187),
}
LIMITS = ((1410,1500),(1515,1620),(1570,1672))
CEILINGS = (2863,3080,3187)


def compute(lib,g):
    errors = []
    marks = {}
    f = g.graph

    def tag(c,w):
        if copyable(c,w):
            return 0
        number = marks.setdefault((c,w.hex()),len(marks)+1)
        assert number<65536
        return number

    @lru_cache(100000)
    def rows(a,p,c):
        out = []
        for j,e,m,w,t,r in f.choices(a,p,c):
            change = sum(map(f.inactive,t))-int(bool(c) and f.inactive(c))
            if change!=int(e==20 and bool(r))-int(a==20):
                continue
            out.append((e if r else 0,r,t,mode(e,m),payload(m,w),tag(j,w)))
        return out

    @Supply
    def supply(v,x,kind,out):
        try:
            a,p = unpack(v)
            t = (chr(x & 65535) if x else '')+(chr(x>>16) if x>>16 else '')
            if kind==0:
                options = set(rows(a,p,t))
            elif kind==2:
                # Aligned copies cannot carry a mark.
                options = {(0,b'','',l,d,0) for l,d in g.rotations(t)}
            else:
                options = set()
                # Replay each predecessor forward before admitting its label.
                for e,r,c in f.suffix(a,p,t) | f.einv.get((a,p,t),set()):
                    for y,z,s,l,d,m in rows(e,r,c):
                        if (y,z,s)==(a,p,t):
                            options.add((e,r,c,l,d,m))
            assert len(options)<=512
            for i,(e,r,c,l,d,m) in enumerate(sorted(options)):
                assert len(c)<=(1 if kind else 2) and '\0' not in c and len(r)<=2
                assert 3<=d<=24 and l%16 in (2,4,8,13)
                z = (e<<16)+int.from_bytes(r,'big')
                assert unpack(z)==(e,r)
                out[i] = Move(z,ord(c[0]) if c else 0,ord(c[1]) if len(c)>1 else 0,l,d,m)
            return len(options)
        except BaseException as exc:
            if not errors:
                errors.append(exc)
            return 0

    pairs = explicit_pairs(f)
    heads = []
    for b,(l,r) in enumerate(LIMITS):
        h = {m:HEADER[m][b] for m in HEADER}
        assert h[2]<=h[1]
        largest = 12+max(h[4]+24,h[8]+13,h[13]+13,h[2]+3)
        assert l+r==CEILINGS[b]+largest-1
        heads.extend(h.get(m,0) for m in range(16))
    limits = (U*6)(*(v for row in LIMITS for v in row))
    values = (U*(3*65536))()
    lib.bounds.argtypes = [Supply,ct.POINTER(U),ct.c_int,ct.POINTER(H),ct.POINTER(U),ct.POINTER(U)]
    lib.bounds.restype = None
    lib.bounds(supply,(U*len(pairs))(*pairs),len(pairs),(H*48)(*heads),limits,values)
    if errors:
        raise errors[0]
    print('Distinct candidate marks evaluated',len(marks))
    for b,cap in enumerate(CEILINGS):
        # No list of permitted marks is provided to the search.
        found = {target:values[b*65536+i] for target,i in marks.items()
                 if values[b*65536+i]<=cap}
        assert found=={target:cost[b] for target,cost in OPTIMA.items()},found
        print('Through',cap,'bits at band',b,sorted(found.items(),key=lambda x:x[1]))


def verify():
    g = Edges()
    assert all(copyable(c,w) for c,_,_,w in [FIRST,*LAST,('姣',26,13,b'\xe6\xaf')])
    assert all(copyable(c,w) for c,row in g.copies.items() for _,e,m,w in row)
    assert all(copyable(c,c.encode()) for c in AN)
    assert capacity(20,'H')==CEILINGS[1]
    with TemporaryDirectory() as tmp:
        lib = Path(tmp)/'words.so'
        run(['g++','-O3','-std=c++17','-shared','-fPIC',
             str(ROOT/'core_word_bounds.cpp'),'-o',str(lib)],check=True)
        compute(ct.CDLL(str(lib)),g)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
