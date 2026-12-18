"""Peak-three bit lower bound with an extra charge per raw byte beyond the first."""
import ctypes as ct
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from core_bits import Edges, MARK, fee, mode, payload
from core_three import run_search
from core_triple_curve import Programs, approaches, audit, bridges, optimum
from emit import render
from optimize import HEADER, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-triple-weight'


def weighted(g):
    with TemporaryDirectory() as tmp:
        so = Path(tmp)/'weight.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',
             str(ROOT/'core_triple_weight.cpp'),'-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        def lower(first,peak,target,left):
            print('Approach',first,'rate',12,flush=True)
            return run_search(lib,g,1,3,peak,target,left,80,12,first)
        assert lower(True,1,291,175)==290
        assert lower(False,1,1817,905)==1816
        assert lower(True,3,1570,738)>=1570
        assert lower(False,3,3097,1552)==3096
    event = 12+HEADER[8][1]+13+12
    assert 1570+event+1816==290+event+3096==3437
    t,r,_,costs = audit(optimum())
    assert costs[1]+12*(len(r)-len(t))==3437
    print('Minimum bits plus 12 per extra byte',3437,flush=True)


class ByteProgram(Programs):
    def extend(self,row,nxt,words):
        for word in words:
            _,e,m,w = word
            label = mode(e,m)
            for x,(d,path) in row.items():
                last,size = x if x else (0,0)
                key = label,size+len(w)
                cost = d+fee(self.h,last,label)+payload(m,w)
                if key not in nxt or cost<nxt[key][0]:
                    nxt[key] = cost,path+(word,)

    def select(self,values):
        out = {}
        for d,path in values:
            size = sum(len(w) for c,e,m,w in path)
            if size not in out or (d,path)<out[size]:
                out[size] = d,path
        return out

    def table(self,approach,bridge):
        head,tail = self.prefix(approach),self.suffix(bridge,1)
        marker = 12+self.h[8]+13
        result = {}
        for n in range(84,89):
            by_size = self.select(
                (a+b+marker,x+(MARK,)+y)
                for i,vals in head.items() for j,opts in tail.items() if i+j+5==n
                for a,x in vals.values() for b,y in opts.values())
            result[n] = [min(value for size,value in by_size.items() if size<=r)
                         for r in range(164,175)]
        self.words.cache_clear()
        return result


def limits(g):
    table = ByteProgram(g,1).table(approaches(g,1),bridges(g,1))
    for n,row in table.items():
        print('Length',n,'lower bounds at caps 164 through 174',[d for d,p in row])
    expected = [2510,2498,2471,2444,2429,2429,2429,2429,2429,2429,2419]
    assert capacity(18,'H')==2504
    for i,want in enumerate(expected):
        limit = i+164
        # Shorter lengths use the length proof. At 89 or more the
        # weighted inequality is weakest at exactly 89.
        long = 3437-12*(limit-89)
        d,path = min(row[i] for row in table.values())
        assert min(2510,max(2419,long),d)==want
        if not i:
            assert want>capacity(18,'H')
            print('Through 164 bytes, at least',want,'bits')
            continue
        text,raw,segs,costs = audit(path)
        assert len(text)==(87 if limit==174 else 84)
        assert len(raw)==(174 if limit==174 else min(limit,168))
        assert d==costs[1]==want<=capacity(18,'H')
        print('Cap',limit,'attained at',len(raw),'bytes',d,'bits',flush=True)
        if limit<=168 or limit==174:
            (OUT/f'{limit}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
            (OUT/f'{limit}.segments').write_text(
                ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs),encoding='utf8')
            (OUT/f'{limit}.png').write_bytes(render(text,raw,'H',18,segs))


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    g = Edges()
    weighted(g)
    limits(g)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
