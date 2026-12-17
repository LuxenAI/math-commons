"""Minimum scalar count for a declared marked core with peak lead exactly three."""
import ctypes as ct
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from block_floor import valid
from core_bits import END, MARK, Edges, Move, Supply, unpack
from core_floor import js
from core_order import shortest
from emit import render, stream
from joint_floor import whole
from optimize import capacity
from projection import SET
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-triple-length'
INF = 500


def explicit_pairs(graph):
    # For the remaining inverse transitions see Graph.suffix. Shift JIS
    # supplies one scalar. A UTF prefix that leaves room for a second
    # scalar in a two-byte word must end with a single ASCII byte.
    assert all(len(c)==1 for c in graph.sjis)
    pairs = set()
    for table in (graph.backward,graph.einv):
        for a,p,t in table:
            if len(t)==2:
                assert not a and not p
                pairs.add(ord(t[0]) | (ord(t[1])<<16))
    return sorted(pairs)


def search(lib,g,forward,reverse,lg,approach,*,bytes_only=False):
    errors = []

    @Supply
    def supply(v,x,back,out):
        try:
            a,p = unpack(v)
            t = (chr(x & 65535) if x else '')+(chr(x>>16) if x>>16 else '')
            if g.changes.cache_info().currsize>50000:
                g.changes.cache_clear()
                g.graph.choices.cache_clear()
            if back:
                if g.invert.cache_info().currsize>40000:
                    g.invert.cache_clear()
                    g.graph.suffix.cache_clear()
                options = {(b,r,c) for b,r,c,_,_ in g.invert(a,p,t)}
                # When a JS word consumes no queued scalar the
                # predecessor must have an empty completed queue.
                for b,r,_ in g.graph.einv.get((a,p,t),()):
                    if any((e,z,s)==(a,p,t) for e,z,s,_,_ in g.changes(b,r,'')):
                        options.add((b,r,''))
            else:
                options = {(b,r,c) for b,r,c,_,_ in g.changes(a,p,t)}
            assert len(options)<=512
            for i,(b,r,c) in enumerate(sorted(options)):
                assert len(c)<=(1 if back else 2) and '\0' not in c and len(r)<=2
                z = (b<<16)+int.from_bytes(r,'big')
                assert unpack(z)==(b,r)
                out[i] = Move(z,ord(c[0]) if c else 0,ord(c[1]) if len(c)>1 else 0,
                              0,0,int(back and not c))
            return len(options)
        except BaseException as exc:
            if not errors:
                errors.append(exc)
            return 0

    assert END==set(map(chr,(0x8c48,0x59e3)))
    assert tuple(map(ord,'±∥‖'))==(0xb1,0x2225,0x2016)
    u = ct.c_uint32
    ptr = ct.POINTER(u)
    lib.length.argtypes = [ct.c_int]*4+[Supply,ptr,ct.c_int,ptr]
    lib.length.restype = ct.c_int
    pairs = explicit_pairs(g.graph)
    data = (u*len(pairs))(*pairs)
    out = (u*(3*(forward+reverse+1)))()
    print('Approach' if approach else 'Bridge','explicit output pairs',len(pairs),flush=True)
    d = lib.length(forward,reverse,lg,int(approach),supply,data,len(pairs),out)
    if errors:
        raise errors[0]
    if d<0:
        raise RuntimeError('State table capacity exceeded')
    if bytes_only:
        return d,out[0]
    if d==INF:
        print('No flagged meeting through',forward+reverse,'steps',flush=True)
        return None
    assert d<=forward+reverse
    print('Minimum flagged distance',d,flush=True)
    states = []
    for i in range(d+1):
        a,p = unpack(out[3*i])
        q = out[3*i+1]+(out[3*i+2]<<32)
        s = ''
        while q:
            s += chr(q & 65535)
            q >>= 16
        states.append((a,p,s))
    return states


def spell(graph,state,following):
    a,p,q = state
    options = [(c,e,m,w) for c,e,m,w,t,r in graph.choices(a,p,q[:1])
               if (e if r else 0,r,q[1:]+t)==following]
    if q and not p and following==(0,b'',q[1:]+q[:1]):
        c = q[0]
        options.append((c,26,4,c.encode()))
    assert options
    return min(options,key=lambda r:(8*len(r[3]) if r[2]==4 else 13,r))


def check(path,stem,want):
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    assert len(path)==len(text)==78 and valid(text)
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
    assert done==text and min(lead)==0 and max(lead)==3 and (8,1) in marks
    segments = [(e,m,b''.join(row[-1] for row in grp))
                for (e,m),grp in groupby(path,key=lambda row:row[1:3])]
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segments]))==text
    prices = [len(stream(v,segments)) for v in (9,10,27)]
    version = next(v for v in range(1,41) if capacity(v,'L')>=prices[int(v>=10)+int(v>=27)])
    assert version==want
    png = render(text,raw,'L',version,segments)
    (OUT/(stem+'.png')).write_bytes(png)
    (OUT/(stem+'.txt')).write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/(stem+'.segments')).write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segments))
    print(stem,len(path),'scalars',len(raw),'bytes, marks',marks,'peak',max(lead),
          'prices',prices,'verified',version,'L')
    if stem=='compact':
        for level,v in (('M',13),('Q',16)):
            assert capacity(v-1,level)<prices[1]<=capacity(v,level)
            (OUT/f'{stem}-{level}.png').write_bytes(render(text,raw,level,v,segments))
            print(stem,'verified',v,level,'capacity',capacity(v,level))
    return prices


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    g = Edges()
    # Recheck the unrestricted minima and recover the seven-step approach.
    basic = shortest(g.graph,True)
    assert len(basic)==49 and basic[8]==MARK
    with TemporaryDirectory() as tmp:
        so = Path(tmp)/'length.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',
             str(ROOT/'core_triple_length.cpp'),'-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        assert search(lib,g,20,18,19,True) is None
        states = search(lib,g,34,32,23,False)
    assert states is not None and len(states)==67
    assert states[0]==(0,b'','‖') and states[-1][:2]==(0,b'')
    assert max(len(q) for a,p,q in states)==3
    c = states[-1][2]
    assert c in END
    bridge = [spell(g.graph,s,t) for s,t in zip(states,states[1:])]
    end = [(c,26,8 if c=='豈' else 13,b'\xe6\xaf'),
           ('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5')]
    assert 1+39+1+37+3 > 1+7+1+len(bridge)+3 == 78
    print('Minimum core length at peak three is 78 scalars')
    check(basic[:9]+bridge+end,'trace',12)
    words = (ROOT/'core_triple_length.txt').read_text(encoding='utf8').splitlines()
    path = [(c,int(e),int(m),bytes.fromhex(w)) for c,e,m,w in (s.split() for s in words)]
    assert check(path,'compact',11)[1]==2554


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
