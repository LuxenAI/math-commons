"""Exact raw-byte and bit minima for the shortest marked cores at peak three."""
from collections import defaultdict
import ctypes as ct
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from block_floor import valid
from core_bits import Edges, unpack
from core_floor import MARK, js
from core_order import shortest
from core_triple_length import ROOT as LENGTH_DIR, search
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, capacity
from projection import SET
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-triple-price'
START = (0,b'','‖',0)
END = (0,b'','豈',0)


def state(tag,lo,hi):
    q = lo+(hi<<32)
    s = ''
    while q:
        s += chr(q & 65535)
        q >>= 16
    return (*unpack(tag & 0x7fffffff),s,tag>>31)


def shortest_edges(g):
    rows = [set() for _ in range(66)]
    Report = ct.CFUNCTYPE(None,*([ct.c_uint32]*7))
    errors = []

    @Report
    def report(i,a,b,c,d,e,f):
        try:
            rows[i].add((state(a,b,c),state(d,e,f)))
        except BaseException as exc:
            errors.append(exc)

    with TemporaryDirectory() as tmp:
        so = Path(tmp)/'dag.so'
        run(['g++','-std=c++17','-O3','-shared','-fPIC','-I'+str(LENGTH_DIR),
             str(ROOT/'core_triple_price.cpp'),'-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        lib.callback.argtypes = [Report]
        lib.callback.restype = None
        lib.callback(report)
        assert search(lib,g,20,18,19,True) is None
        # Same search interface, followed by both decreasing-distance traversals.
        path = search(SimpleNamespace(length=lib.dag),g,34,32,23,False)
    if errors:
        raise errors[0]
    assert len(path)==67 and all(rows)
    assert sum(map(len,rows))==104
    assert {t for s,t in rows[33]}=={(26,b'\xe8\x90','解',1)}
    assert {s for s,t in rows[34]}=={(26,b'\xe8\x90','解',0)}
    print('Unique meeting at layer 34, queue 解, unfinished E8 90 on 26')
    return rows


def choices(g,s,t):
    a,p,q = s[:3]
    out = {(c,e,m,w) for c,e,m,w,z,r in g.graph.choices(a,p,q[:1])
           if (e if r else 0,r,q[1:]+z)==t[:3]}
    if q and not p and t[:3]==(0,b'',q[1:]+q[:1]):
        c = q[0]
        out.update(g.copies[c])
        out.add((c,26,4,c.encode()))
    # A packed ASCII word would require tracking its packing phase.
    # It cannot occur anywhere on these 60 shortest bridge routes.
    assert out and all(c not in AN and m in (4,8,13) for c,e,m,w in out)
    return sorted(out)


def restore(g,rows):
    def point(i,s):
        # The meeting has different flags for the two halves.
        return s[:3] if i==34 else s

    edges = []
    counts = {START:1}
    for i,pairs in enumerate(rows):
        layer = {}
        nxt = defaultdict(int)
        for s,t in sorted(pairs):
            a,b = point(i,s),point(i+1,t)
            assert (a,b) not in layer and a in counts
            layer[a,b] = choices(g,s,t)
            nxt[b] += counts[a]
        edges.append(layer)
        counts = nxt
    assert counts=={END:60}
    assert all(e!=20 for words in edges[0].values() for _,e,_,_ in words)
    print('Bridge edges',sum(map(len,edges)),'state paths',counts[END],'final singleton 豈')
    return edges


def minimum(edges,basic,band,raw_first=False):
    # In the byte run the ordered cost is (raw bytes, bits). All
    # other runs hold the first component at zero.
    def extend(row,nxt,word):
        c,e,m,w = word
        assert m in (4,8,13)
        payload = len(w)*8 if m==4 else 13
        for (a,h),((count,price),path) in row.items():
            extra = 12*(e!=a)+HEADER[m][band]*((e,m)!=(a,h))+payload
            value = (count+len(w)*raw_first,price+extra),path+(word,)
            if (e,m) not in nxt or value<nxt[e,m]:
                nxt[e,m] = value

    def fixed(row,words):
        nxt = {}
        for word in words:
            extend(row,nxt,word)
        return nxt

    # The first eight and final three words have unique spellings.
    # The event allows either Kanji or Byte under the same assignment.
    head = {(0,0):((0,0),())}
    for word in basic[:8]:
        head = fixed(head,[word])
    assert basic[7][1]!=20 and basic[8]==MARK
    head = fixed(head,[MARK,('∥',20,4,MARK[-1])])
    rows = {START:head}
    for layer in edges:
        nxt = defaultdict(dict)
        for (s,t),words in layer.items():
            for word in words:
                extend(rows[s],nxt[t],word)
        rows = nxt
    assert basic[-3][0]==END[2]
    last = rows[END]
    for word in basic[-3:]:
        last = fixed(last,[word])
    (size,total),path = min(last.values())
    return (size if raw_first else total),path


def verify_words(path,stem):
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    assert len(text)==len(path)==78 and valid(text)
    for c,e,m,w in path:
        assert len(c)==1 and ord(c)<65536 and e in SET
        if m==4:
            assert w==c.encode() if e==26 else 1<=len(w)<=2
        else:
            assert m in (8,13) and len(w)==2
    cells = js([(m,e,w) for c,e,m,w in path])
    assert all(row[0]==c for row,(_,c) in zip(path,cells,strict=True))
    lead,done,marked = [],'',[]
    for e,items in groupby(path,key=lambda row:row[1]):
        block = list(items)
        if block==[MARK]:
            marked.append((len(lead),len(done)-len(lead)))
        p,before = b'',done
        for _,_,m,w in block:
            t,p = read(e,p,w)
            done += t
            assert text.startswith(done)
            lead.append(len(done)-len(lead)-1)
            assert p or lead[-1] or len(lead)==78
        assert not p and done==before+whole(e,b''.join(w for c,a,m,w in block))
    assert done==text and min(lead)==0 and max(lead)==3 and (8,1) in marked
    segments = [(e,m,b''.join(row[-1] for row in grp))
                for (e,m),grp in groupby(path,key=lambda row:row[1:3])]
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segments]))==text
    prices = [len(stream(v,segments)) for v in (9,10,27)]
    (OUT/(stem+'.txt')).write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/(stem+'.segments')).write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segments))
    print(stem,len(raw),'bytes, prices',prices)
    return prices,text,raw,segments


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    g = Edges()
    basic = shortest(g.graph,True)
    assert len(basic)==49
    edges = restore(g,shortest_edges(g))
    results = [minimum(edges,basic,b) for b in range(3)]
    minima = [x for x,p in results]
    assert minima==[2412,2554,2662]
    print('Minimum prices at 78 scalars',minima)
    size,small = minimum(edges,basic,1,raw_first=True)
    assert size==151 and small==results[0][1]
    print('Minimum bytes',size,'also attained at the narrow bit minimum')
    assert results[1][1]==results[2][1]
    prices,text,raw,segs = verify_words(results[0][1],'narrow')
    assert len(raw)==size and prices==[minima[0],2566,2672]
    (OUT/'narrow.png').write_bytes(render(text,raw,'L',11,segs))
    prices,text,raw,segs = verify_words(results[1][1],'minimum')
    assert len(raw)==152 and prices==[2414,*minima[1:]]
    for level,want in zip('LMQH',(11,13,16,19),strict=True):
        v = next(i for i in range(1,41)
                 if capacity(i,level)>=minima[int(i>=10)+int(i>=27)])
        assert v==want and len(stream(v,segs))==minima[1]
        (OUT/f'minimum-{level}.png').write_bytes(render(text,raw,level,v,segs))
        print(level,'previous',capacity(v-1,level),'verified',v,'capacity',capacity(v,level))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
