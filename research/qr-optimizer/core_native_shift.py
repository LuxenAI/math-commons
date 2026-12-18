"""Prove and render a shortest native boundary shift at completed lead <= 3."""
from collections import defaultdict
from io import StringIO
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from core_floor import copyable, js
from core_native_align import add_bytes, native, reverse
from emit import render, stream
from joint_floor import whole
from optimize import band_of, capacity
from paired import declared
from parallel_full import eci_blocks, live_scalar_graph, lower, segments
from projection import SET, js as js_floor
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-native-shift'
EXCEPTIONS = '—ⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ€'


def graph(auto,*,annotated=False):
    alphabet = {c for c,w in auto}
    assert all(0x80<=ord(c)<=0xffff for c in alphabet)
    assert all(w[0]>=128 and len(w)==2 for c,w in auto)
    assert all((c in EXCEPTIONS) == (not copyable(c,w)) for c,w in auto)
    assert sum(c in EXCEPTIONS for c,w in auto)==12

    # Outside UTF-8 every successful native word boundary is complete.
    # For the DBCS pages a first byte on its own cannot spell a target.
    for a in {w[:1] for c,w in auto}:
        for e in (20,28,29,30):
            assert whole(e,a) not in alphabet
    prefixes = {c.encode()[:i] for c in alphabet for i in range(1,len(c.encode()))}
    assert len(prefixes)==369
    edges = set()
    labels = defaultdict(set)
    def add(p,c,r,t,e,w):
        edges.add((p,c,r,t))
        if annotated:
            labels[p,c,r,t].add((e,w))

    start = set()
    for c,w in auto:
        has_copy = False
        for e in SET:
            z = read(e,b'',w)
            if not z:
                continue
            t,r = z
            if not all(d in alphabet for d in t):
                continue
            assert not r or e==26
            if r and r not in prefixes:
                continue
            assert len(t)<=2 and not (t and r)
            if len(t)==2:
                assert t[-1]!=c  # No recovery from a negative lead.
                if t[0]==c:
                    start.add((c,e,w,t[1:]))
            if t==c:
                has_copy = True
            add(b'',c,r,t,e,w)
        assert has_copy==(c not in EXCEPTIONS)
    assert start=={('”',15,b'\xa1\xb1','±')}

    # Across a UTF-8 boundary exactly one non-ASCII BMP scalar completes.
    # Either one or two of its bytes are still needed.
    by_word = defaultdict(set)
    by_first = defaultdict(set)
    for c,w in auto:
        by_word[w].add(c)
        if w[1:] in prefixes:
            by_first[w[:1]].add((c,w[1:]))
    for d in alphabet:
        u = d.encode()
        for c,r in by_first[u[-1:]]:
            add(u[:-1],c,r,d,26,u[-1:]+r)
        if len(u)==3:
            for c in by_word[u[1:]]:
                add(u[:1],c,b'',d,26,u[1:])

    # At zero completed lead a pending prefix can survive or be closed.
    # The completed C++ character must be the current JS character.
    empty = {(p,c,r) for p,c,r,t in edges if p and t==c}
    assert all(c not in EXCEPTIONS for p,c,r in empty)
    assert {(p,c) for p,c,r in empty if not r}=={(b'\xe4','亥')}
    print('Only opener',start.pop(),'only last character 亥')
    print('UTF-8 prefixes, ordinary edges, empty-queue continuations',
          len(prefixes),len(edges),len(empty))
    assert (len(edges),len(empty))==(163827,15)
    ids = {p:i for i,p in enumerate([b'']+sorted(prefixes))}
    table = StringIO()
    if annotated:
        from mappings import PLAIN
        for p,c,r,t in sorted(edges):
            if c in EXCEPTIONS:
                continue
            packed = sum(ord(d)<<(16*i) for i,d in enumerate(t))
            for e,w in sorted(labels[p,c,r,t]):
                assert (c,w) in auto
                mode = 13 if PLAIN.get(c)==w else 8
                page = 20 if mode==8 else 30 if c=='·' else 29
                print(ids[p],ord(c),ids[r],packed,e,mode,page,file=table)
                if p and t==c:
                    print(ids[p],0,ids[r],0,e,mode,page,file=table)
        return table.getvalue()
    for p,c,r,t in sorted(edges):
        packed = sum(ord(d)<<(16*i) for i,d in enumerate(t))
        print(ids[p],ord(c),ids[r],packed,int(c in EXCEPTIONS),file=table)
    for p,c,r in sorted(empty):
        print(ids[p],0,ids[r],0,0,file=table)
    return table.getvalue()


def search(table):
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'shift'
        run(['g++','-std=c++17','-O3',ROOT/'core_native_shift.cpp','-o',exe],check=True)
        result = run([exe],input=table,text=True,capture_output=True,check=True)
        print(result.stdout,end='')


def record(name,text,raw,plan):
    assert b''.join(w for e,m,w in plan)==raw
    prices = tuple(len(stream(v,plan)) for v in (1,10,27))
    v = next(v for v in range(1,41) if prices[band_of(v)]<=capacity(v,'L'))
    image = render(text,raw,'L',v,plan)
    (OUT/(name+'.png')).write_bytes(image)
    (OUT/(name+'.txt')).write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in plan))
    print(name,prices,f'{v}-L verified')
    return prices


def witness(auto):
    rows = []
    for line in (ROOT/'core_native_shift.txt').read_text(encoding='utf8').splitlines():
        c,e,m,h = line.split()
        rows.append((c,int(e),int(m),bytes.fromhex(h)))
    text = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    print('Witness scalars, raw bytes',len(text),len(raw))
    assert len(text)==67 and all((c,w) in auto for c,e,m,w in rows)
    assert ''.join(whole(e,b''.join(w for _,_,_,w in group))
                   for e,group in groupby(rows,key=lambda row:row[1]))==text
    q,p = '',b''
    peak = 0
    for i,(c,e,m,w) in enumerate(rows):
        if p:
            assert e==rows[i-1][1]==26
        t,p = read(e,p,w)
        assert (q+t).startswith(c)
        q = (q+t)[1:]
        peak = max(peak,len(q))
        assert bool(q or p)==(i+1<len(rows))
    assert peak==2
    print('Maximum completed lead',peak)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    for tag,expected in [('automatic',(1223,1273,1323)),('shifted',(2191,2295,2399))]:
        words = [(0 if tag=='automatic' else e,m,w) for c,e,m,w in rows]
        plan = [(e,m,b''.join(w for _,_,w in g))
                for (e,m),g in groupby(words,key=lambda row:row[:2])]
        assert ''.join(c for _,c in js([(m,e,w) for e,m,w in plan]))==text
        assert record(tag,text,raw,plan)==expected
    assert tuple(js_floor(text,raw)['implicit'])==(1223,1273,1323)

    # Check the price caveat independently of the lead cap.
    blocks = eci_blocks(text,raw,live_scalar_graph(text,raw))
    options = lower(text,raw,blocks,segments(raw,blocks))
    prices = tuple(map(min,zip(*(p for p,_ in options.values()),strict=True)))
    assert prices==(1518,1573,1623)
    plans = [declared(text,raw,b) for b in range(3)]
    assert tuple(p.bits for p in plans)==prices
    print('Declared minima over all assignments',prices)
    assert record('declared',text,raw,plans[0].segments)[0]==prices[0]


def check():
    auto,words = native()
    add_bytes(words)
    reverse(auto,words)
    search(graph(auto))
    witness(auto)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
