"""Exact peak-three bit prices from the shortest length through 87 scalars."""
from collections import defaultdict
import ctypes as ct
from functools import cache
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from block_floor import valid
from core_bits import Edges, decode, fee, key, mode, payload
from core_floor import FIRST, MARK, js
from core_order import moves
from core_scale import plan
from core_triple_length import search
from core_triple_price import START, state
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, capacity
from projection import SET
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-triple-curve'
LEFT,RIGHT = 39,36
OPEN = (0,b'','±')
TARGET = (0,b'','∥')


def bridges(g,extra=0):
    assert extra in (0,1,2)
    rows = defaultdict(set)
    Report = ct.CFUNCTYPE(None,*([ct.c_uint32]*8))
    errors = []

    @Report
    def report(part,i,a,b,c,d,e,f):
        try:
            rows[part,i].add((state(a,b,c),state(d,e,f)))
        except BaseException as exc:
            errors.append(exc)

    with TemporaryDirectory() as tmp:
        so = Path(tmp)/'curve.so'
        run(['g++','-std=c++17','-O3','-shared','-fPIC',
             str(ROOT/'core_triple_curve.cpp'),'-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        lib.callback.argtypes = [Report]
        lib.callback.restype = None
        lib.callback(report)
        assert search(lib,g,24,22,22,True) is None
        path = search(SimpleNamespace(length=lib.curve),g,LEFT,RIGHT+extra,25+int(extra>0),False)
    if errors:
        raise errors[0]
    assert len(path)==67 and len(rows[1,0])==(475,659,913)[extra]
    print('Compatible cuts',len(rows[1,0]),'layered edges including cuts',sum(map(len,rows.values())))
    return rows


def approaches(g,extra=0):
    assert extra in (0,1,2)
    # One opening, one event, at least 66 bridge words and the last three.
    limit = 16+extra
    distance = {TARGET:0}
    layer = {TARGET}
    for d in range(1,limit+1):
        parents = {decode(k) for s in layer for k,_,_ in g.adjacent(key(*s),True)}
        layer = {s for s in parents if len(s[2])<=2 and s not in distance}
        distance.update(dict.fromkeys(layer,d))
    assert distance[OPEN]==7
    layer = {OPEN}
    rows = []
    for d in range(1,limit+1):
        edges = set()
        for s in layer:
            # moves includes rotations on queues of at least two entries.
            nxt = {t for _,t in moves(g.graph,s,False,True)}
            if not s[1] and len(s[2])==1:
                nxt.add(s)
            edges.update((s,t) for t in nxt if distance.get(t,limit+1)<=limit-d)
        rows.append(edges)
        layer = {t for s,t in edges}
    return rows


class Programs:
    def __init__(self,g,band):
        self.g = g
        self.h = {m:HEADER[m][band] for m in HEADER}

    @cache
    def words(self,s,t):
        a,p,q = s
        out = {(c,e,m,w) for c,e,m,w,z,r in self.g.graph.choices(a,p,q[:1])
               if (e if r else 0,r,q[1:]+z)==t}
        if q and not p and t==(0,b'',q[1:]+q[:1]):
            c = q[0]
            out.update(self.g.copies[c])
            out.add((c,26,4,c.encode()))
            if c in AN:
                out.update((c,e,2,c.encode()) for e in SET-{25})
        assert out
        return sorted(out)

    def extend(self,row,nxt,words):
        for word in words:
            _,e,m,w = word
            y = mode(e,m)
            for x,(d,path) in row.items():
                cost = d+fee(self.h,x,y)+payload(m,w)
                if y not in nxt or cost<nxt[y][0]:
                    nxt[y] = cost,path+(word,)

    def advance(self,rows,edges):
        nxt = defaultdict(dict)
        for s,t in sorted(edges):
            if s in rows:
                self.extend(rows[s],nxt[t],self.words(s[:3],t[:3]))
        return nxt

    def fixed(self,row,words):
        for word in words:
            nxt = {}
            self.extend(row,nxt,[word])
            row = nxt
        return row

    def select(self,values):
        return min(values)

    def prefix(self,rows):
        current = {OPEN:self.fixed({0:(0,())},[FIRST])}
        out = {}
        for i,edges in enumerate(rows,1):
            current = self.advance(current,edges)
            if TARGET in current:
                out[i] = self.select(current[TARGET].values())
        assert set(out)==set(range(7,len(rows)+1))
        return out

    def suffix(self,rows,extra=0):
        # The isolated declaration requires a fresh declaration and
        # header at the start of the suffix, even for the same ECI.
        current = {START:{0:(0,())}}
        for i in range(LEFT):
            current = self.advance(current,rows[0,i])
        cut = defaultdict(dict)
        for s,t in sorted(rows[1,0]):
            assert s[:3]==t[:3] and (s[3] or t[3])
            if s in current:
                for label,value in current[s].items():
                    if label not in cut[t] or value<cut[t][label]:
                        cut[t][label] = value
        out = {}
        for j in range(66-LEFT,RIGHT+extra+1):
            current = cut
            for i in range(j):
                current = self.advance(current,rows[j,i])
            candidates = []
            for (a,p,c,k),row in current.items():
                assert not a and not p and c in '豈姣' and not k
                ending = [(c,26,8 if c=='豈' else 13,b'\xe6\xaf'),
                          ('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5')]
                candidates.extend(self.fixed(row,ending).values())
            out[LEFT+j] = self.select(candidates)
        return out

    def prices(self,approach,bridge):
        start = self.prefix(approach)
        finish = self.suffix(bridge)
        marker = min(12+self.h[8]+13,12+self.h[4]+16)
        assert marker==12+self.h[8]+13
        print('Approach including first word',[d for d,p in start.values()])
        print('Bridge including last three',[d for d,p in finish.values()])
        best = {}
        for n in range(78,88):
            value = min((a+b+marker,x+(MARK,)+y)
                        for i,(a,x) in start.items() for j,(b,y) in finish.items() if i+j+5==n)
            assert len(value[1])==n
            best[n] = value
        self.words.cache_clear()
        return best


def audit(words,peak=3):
    text,raw,segs = plan(words)
    assert valid(text) and len(text)==len(words)
    assert all(m in (4,8,13) and e in SET for _,e,m,w in words)
    for c,e,m,w in words:
        assert len(c)==1 and ord(c)<65536
        if m==4:
            assert w==c.encode() if e==26 else 1<=len(w)<=2
        else:
            assert len(w)==2
    assert all(c==v for (c,*_),(_,v) in zip(words,js([(m,e,w) for _,e,m,w in words]),strict=True))
    assert ''.join(v for _,v in js([(m,e,w) for e,m,w in segs]))==text
    done,lead,marked = '',[],False
    for e,items in groupby(words,key=lambda word:word[1]):
        block = list(items)
        if len(block)==1 and block[0] in (MARK,('∥',20,4,MARK[-1])):
            marked |= len(done)==len(lead)+1
        before,p = done,b''
        for _,_,_,w in block:
            part,p = read(e,p,w)
            done += part
            assert text.startswith(done)
            lead.append(len(done)-len(lead)-1)
            assert p or lead[-1] or len(lead)==len(text)
        assert not p and done==before+whole(e,b''.join(w for _,_,_,w in block))
    assert done==text and marked and min(lead)==0 and max(lead)==peak
    costs = tuple(len(stream(v,segs)) for v in (9,10,27))
    return text,raw,segs,costs


def witness(words,stem,band,want):
    text,raw,segs,costs = audit(words)
    assert costs[band]==want
    level = 'H'
    version = next(v for v in range(10,27) if capacity(v,level)>=costs[1])
    (OUT/f'{stem}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/f'{stem}.words').write_text(
        ''.join(f'{c} {e} {m} {w.hex()}\n' for c,e,m,w in words),encoding='utf8')
    (OUT/f'{stem}.png').write_bytes(render(text,raw,level,version,segs))
    return costs,version


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    g = Edges()
    bridge = bridges(g)
    approach = approaches(g)
    expected = [
        [2412,2428,2428,2408,2405,2378,2302,2322,2325,2283],
        [2554,2570,2582,2557,2549,2510,2429,2457,2458,2419],
        [2662,2678,2688,2657,2650,2602,2515,2543,2546,2499],
    ]
    assert capacity(17,'H')==2264 and capacity(18,'H')==2504 and capacity(19,'H')==2728
    for band in range(3):
        best = Programs(g,band).prices(approach,bridge)
        assert [v for v,path in best.values()]==expected[band]
        for n,(d,path) in best.items():
            costs,v = witness(path,f'{n}-{band}',band,d)
            if band==1:
                assert v==(19 if n<84 else 18)
                if n==84:
                    assert plan(path)==plan(optimum())
            print('Band',band,'scalars',n,'minimum',d,'witness',costs,'verified',v,'H',flush=True)
    print('First fit at 18-H is 84 scalars. At 83 the shortfall is',expected[1][5]-2504)


def optimum():
    rows = (ROOT/'core_three_84.txt').read_text(encoding='utf8').splitlines()
    return [(c,int(e),int(m),bytes.fromhex(w)) for c,e,m,w in (s.split() for s in rows)]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
