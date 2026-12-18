"""Test for cheaper cores at higher peaks using ordered word boundaries."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import ctypes as ct
from core_bits import Edges, H, PH, Supply, Move, unpack, END
from core_peak import meeting, mode
from optimize import HEADER, capacity


def explore(lib,g,band,peak,extra,shift):
    cap = peak
    h = {m:HEADER[m][band] for m in HEADER}
    total = (1658,1761,1831)[band]+extra
    left = (830,882,919)[band]+shift
    largest = 12+max(h[4]+24,h[8]+13,h[13]+13,h[2]+3)
    return run_search(lib,g,band,cap,peak,total,left,largest)


def run_search(lib,g,band,cap,peak,total,left,largest,rate=0,approach=False):
    errors = []
    h = {m:HEADER[m][band] for m in HEADER}
    right = total+largest-2-left

    @Supply
    def supply(v,x,back,out):
        try:
            a,p = unpack(v)
            t = (chr(x & 65535) if x else '')+(chr(x>>16) if x>>16 else '')
            if back:
                # C++ also caches the supplied moves within each search.
                if g.invert.cache_info().currsize>90000:
                    g.invert.cache_clear()
                    g.graph.suffix.cache_clear()
                options = list(g.invert(a,p,t))
                # The predecessor may have only a pending prefix.
                for b,r,_ in g.graph.einv.get((a,p,t),()):
                    for e,z,s,l,d in g.changes(b,r,''):
                        if (e,z,s)==(a,p,t):
                            options.append((b,r,'',l,d))
            else:
                options = list(g.changes(a,p,t))
            if not p and len(t)==1:
                options.extend((0,b'',t,l,d) for l,d in g.rotations(t))
            assert len(options)<=512
            for i,(b,r,s,l,d) in enumerate(options):
                assert len(s)<=(1 if back else 2) and '\0' not in s and len(r)<=2
                if rate:
                    # Merged packing has one raw byte per scalar.
                    assert d in (3,8,13,16,24)
                    d += rate*(0 if d<=8 else 2 if d==24 else 1)
                assert 3<=d and 12+h[l%16]+d<=largest
                z = (b<<16)+int.from_bytes(r,'big')
                assert unpack(z)==(b,r)
                out[i] = Move(z,ord(s[0]) if s else 0,ord(s[1]) if len(s)>1 else 0,l,d,int(back and not s))
            return len(options)
        except BaseException as exc:
            errors.append(exc)
            return 0

    assert END==set(map(chr,(0x8c48,0x59e3))) and chr(0x2016)=='‖'
    join = lib.weighted if rate else lib.join
    extra = [rate,int(approach)] if rate else []
    assert rate or not approach
    join.argtypes = [ct.c_int]*4+[PH,Supply]+[ct.c_int]*len(extra)
    join.restype = ct.c_int
    headers = (H*16)(*(h.get(i,0) for i in range(16)))
    print('Band',band,'target',total,'peak',peak,'cap',cap,flush=True)
    best = join(left,right,cap,peak,headers,supply,*extra)
    if errors:
        raise errors[0]
    print('Best join',best if best<30000 else None,flush=True)
    return best


def bound(lib,g,band):
    h = {m:HEADER[m][band] for m in HEADER}
    start = (188,194,200)[band]
    marker = 12+min(h[8]+13,h[4]+16)
    free = (1292,1384,1444)[band]
    suffix = (1658,1761,1831)[band]
    # Every approach reaching three must have reached two.
    first = [('±',mode(15,13),25+h[13],1)]
    rows = meeting(g,h,first,[('∥',0,0,0)],800,360,None)
    assert all(d>=800 for d,n in rows)
    assert 800+free>=start+suffix+200
    # Positive control against the independent Python search in core_peak.
    assert explore(lib,g,band,2,16,0)==suffix
    assert explore(lib,g,band,3,200,100)>=suffix+200
    floor = start+marker+suffix+200
    print('Peak three lower bound',floor,flush=True)
    return floor


def verify():
    g = Edges()
    floors = []
    with TemporaryDirectory() as folder:
        so = Path(folder)/'three.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',str(Path(__file__).with_suffix('.cpp')),
             '-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        for band in range(3):
            floors.append(bound(lib,g,band))
    assert floors==[2083,2194,2272]
    for level,v in zip('LMQH',(10,11,14,16),strict=True):
        first = next(i for i in range(1,41)
                     if capacity(i,level)>=floors[int(i>=10)+int(i>=27)])
        assert first==v+1
        print(level,'through version',v,'capacity',capacity(v,level),
              'excluded, need at least version',first)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
