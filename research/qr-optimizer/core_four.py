"""Exact minimum text length for a marked core at peak four. See CORE_FOUR.md."""
import ctypes as ct
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from block_floor import valid
from core_bits import MARK, Edges
from core_floor import js
from core_order import shortest
from core_triple_length import search
from emit import render, stream
from joint_floor import whole
from optimize import capacity
from projection import SET
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-four'


def witness():
    OUT.mkdir(exist_ok=True,parents=True)
    words = (ROOT/'core_four.txt').read_text(encoding='utf8').splitlines()
    path = [(c,int(e),int(m),bytes.fromhex(w)) for c,e,m,w in (s.split() for s in words)]
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    assert len(path)==len(text)==84 and valid(text)
    for c,e,m,w in path:
        assert len(c)==1 and ord(c)<65536 and e in SET
        if m==4:
            assert w==c.encode() if e==26 else 1<=len(w)<=2
        else:
            assert m in (8,13) and len(w)==2
    cells = js([(m,e,w) for c,e,m,w in path])
    assert all(row[0]==c for row,(_,c) in zip(path,cells,strict=True))
    done = ''
    lead = []
    marks = []
    for e,items in groupby(path,key=lambda row:row[1]):
        block = list(items)
        if block==[MARK]:
            marks.append((len(lead),len(done)-len(lead)))
        before = done
        prefix = b''
        for c,_,m,w in block:
            emitted,prefix = read(e,prefix,w)
            done += emitted
            assert text.startswith(done)
            lead.append(len(done)-len(lead)-1)
            assert prefix or lead[-1] or len(lead)==len(text)
        assert not prefix and done==before+whole(e,b''.join(row[-1] for row in block))
    assert done==text and min(lead)==0 and max(lead)==4 and (8,1) in marks
    segments = [(e,m,b''.join(row[-1] for row in grp))
                for (e,m),grp in groupby(path,key=lambda row:row[1:3])]
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segments]))==text
    prices = [len(stream(v,segments)) for v in (9,10,27)]
    assert len(raw)==168 and prices==[2653,2823,2937]
    (OUT/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/'input.segments').write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segments))
    print('Witness',len(path),'scalars',len(raw),'bytes, marks',marks,'peak',max(lead),
          'prices',prices,'peak word positions',[i for i,x in enumerate(lead) if x==4])
    for level,want in zip('LMQH',(12,14,17,20),strict=True):
        v = next(i for i in range(1,41) if prices[int(i>=10)+int(i>=27)]<=capacity(i,level))
        assert v==want
        png = render(text,raw,level,v,segments)
        (OUT/f'{level}.png').write_bytes(png)
        print('Verified',v,level,'capacity',capacity(v,level))


def verify():
    g = Edges()
    basic = shortest(g.graph,True)
    assert len(basic)==49 and basic[8]==MARK
    with TemporaryDirectory() as tmp:
        so = Path(tmp)/'four.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared','-I.',
             str(ROOT/'core_four.cpp'),'-o',str(so)],check=True)
        dll = ct.CDLL(str(so))
        lib = SimpleNamespace(length=dll.cube)

        def test(left,right,cap,approach=False):
            # Use the existing forward and inverse supply callback. Its
            # scalar-return interface skips the optional predecessor trace.
            print('Peak',cap,'split',left,right,flush=True)
            hit,_ = search(lib,g,left,right,cap,approach,bytes_only=True)
            return hit

        # A positive and a negative control from the peak-three proof.
        assert test(34,32,3)==34
        assert test(24,22,4,True)==0
        assert test(37,35,4)==37

    assert 1+47+1+37+3 > 1+7+1+72+3 == 84
    witness()
    print('Minimum core length at peak four is 84 scalars')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
