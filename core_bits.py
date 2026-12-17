"""Standalone bit minima at an isolated 81 61 block. See CORE_BITS.md."""
from array import array
from collections import defaultdict
import ctypes as ct
from functools import cache
from heapq import heappop, heappush
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from core_bytes import audit, decode
from core_floor import END, MARK, Graph, boundaries, key, labels, minimum
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, capacity
from projection import SET


def mode(e,m):
    return e*16+m


def payload(m,w):
    # Combine Numeric and Alphanumeric at three bits per character.
    return 3 if m==2 else 8*len(w) if m==4 else 13


def fee(headers,x,y):
    return 0 if x==y else headers[y%16]+12*((x>>4)!=(y>>4))


class Edges:
    """Keep the original ordered graph, restoring the price of each word."""
    def __init__(self):
        self.copies = defaultdict(set)
        data = labels(self.copies)
        boundaries(*data)
        self.graph = Graph(*data)
        audit(self.graph)
        for c,m,w in data[0]:
            for e in SET:
                if whole(e,w)==c:
                    self.copies[c].add((c,e,m,w))
        for c in AN:
            assert all(whole(e,c.encode())==c for e in SET-{25})

    @cache
    def rotations(self,c):
        options = self.copies[c]|{(c,26,4,c.encode())}
        if c in AN:
            options.update((c,e,2,c.encode()) for e in SET-{25})
        best = {}
        for _,e,m,w in options:
            y = mode(e,m)
            best[y] = min(best.get(y,100),payload(m,w))
        return tuple(sorted(best.items()))

    @cache
    def changes(self,a,p,c):
        g = self.graph
        out = set()
        for _,e,m,w,t,r in g.choices(a,p,c):
            change = sum(map(g.inactive,t))-int(bool(c) and g.inactive(c))
            if change!=int(e==20 and bool(r))-int(a==20):
                continue
            out.add((e if r else 0,r,t,mode(e,m),payload(m,w)))
        return tuple(sorted(out))

    @cache
    def invert(self,a,p,t):
        # Recheck each predecessor against the forward table for its
        # assignment, mode, payload and exact unfinished character.
        out = set()
        for e,r,c in self.graph.suffix(a,p,t):
            for b,z,s,l,d in self.changes(e,r,c):
                if (b,z,s)==(a,p,t):
                    out.add((e,r,c,l,d))
        return tuple(sorted(out))

    def adjacent(self,k,back):
        a,p,q = decode(k)
        if not p and len(q)>1:
            v = q[-1:]+q[:-1] if back else q[1:]+q[:1]
            n = key(0,b'',v)
            if n!=k:
                for l,d in self.rotations(q[-1] if back else q[0]):
                    yield n,l,d
        if back:
            for i in range(min(2,len(q))+1):
                n = len(q)-i
                for e,r,c,l,d in self.invert(a,p,q[n:]):
                    v = key(e,r,c+q[:n])
                    if v!=k:
                        yield v,l,d
            for e,r,_ in self.graph.einv.get((a,p,q),()):
                for b,z,s,l,d in self.changes(e,r,''):
                    if (b,z,s)==(a,p,q):
                        yield key(e,r,''),l,d
        else:
            for e,r,t,l,d in self.changes(a,p,q[:1]):
                if not r and not q[1:] and not t:
                    continue
                v = key(e,r,q[1:]+t)
                if v!=k:
                    yield v,l,d

    def letter_bounds(self):
        # Even if all words shared their preceding header, this much
        # payload is necessary to remove each particular queue entry.
        pay = [13]*65536
        for i in range(128):
            pay[i] = 8
        for c,opts in self.copies.items():
            for _,e,m,w in opts:
                pay[ord(c)] = min(pay[ord(c)],payload(m,w))
        for c in AN:
            pay[ord(c)] = 3
        for c,rows in self.graph.forward.items():
            assert all(pay[ord(c)]<=payload(m,w) for e,m,w,t,r in rows)
        for (e,c),rows in self.graph.words.items():
            assert all(pay[ord(c)]<=payload(m,w) for m,w in rows)
        return pay


def approach(g,h):
    heap = [(25+h[13],key(0,b'','±'),mode(15,13))]
    target = key(0,b'','∥')
    seen = set()
    while heap:
        value,k,x = heappop(heap)
        if (k,x) in seen:
            continue
        seen.add((k,x))
        if k==target:
            assert value==8*13+3*(12+h[13])
            return value
        for n,y,d in g.adjacent(k,False):
            heappush(heap,(value+fee(h,x,y)+d,n,y))
    raise AssertionError('No approach')


def reverse(g,h,limit):
    # Prepending a word charges a header at the right end of a run.
    rows = [[] for _ in range(limit+1)]
    for c in END:
        m = 8 if c=='豈' else 13
        price = 39+12+h[8]+h[13]*(1+(m==13))
        rows[price].append((key(0,b'',c),mode(26,m)))
    dist = {}
    best = {}
    for price,row in enumerate(rows):
        for k,x in row:
            if k in best and price>=best[k]+12+h[x%16]:
                continue
            z = x.to_bytes(2,'little')+k
            if z in dist:
                continue
            dist[z] = price
            best.setdefault(k,price)
            if price+3>limit:
                continue
            for n,y,d in g.adjacent(k,True):
                value = price+fee(h,x,y)+d
                if value<=limit and (n not in best or value<best[n]+12+h[y%16]):
                    rows[value].append((n,y))
        row.clear()
    g.graph.suffix.cache_clear()
    g.invert.cache_clear()
    return dist,best


U = ct.c_uint32
H = ct.c_uint16
PH = ct.POINTER(H)


class Move(ct.Structure):
    _fields_ = [('prefix',U),('first',H),('second',H),('label',H),('body',H),('missing',H)]


Supply = ct.CFUNCTYPE(ct.c_int,U,U,U,ct.POINTER(Move))
Report = ct.CFUNCTYPE(None,U,U,PH,U,U)


def unpack(v):
    return v>>16,(v&65535).to_bytes(2 if (v&65535)>255 else 1,'big') if v else b''


def forward(lib,g,h,targets,limit):
    data = array('H')
    alphabet = set()
    for k in targets:
        a,p,q = decode(k)
        data.extend((int.from_bytes(p,'big'),a,len(q)))
        data.extend(map(ord,q))
        alphabet.update(q)
    scores = g.letter_bounds()
    hits = set()
    errors = []

    @Supply
    def supply(v,x,copy,out):
        try:
            a,p = unpack(v)
            c = chr(x) if x else ''
            options = list(g.changes(a,p,c))
            if copy:
                options.extend((0,b'',c,l,d) for l,d in g.rotations(c))
            assert len(options)<=256
            for i,(b,r,t,l,d) in enumerate(options):
                assert len(t)<=2 and '\0' not in t and len(r)<=2 and b'\0' not in r
                assert len(t)<=len(c) or d>=13
                z = (b<<16)+int.from_bytes(r,'big')
                missing = sum(scores[ord(j)] for j in t if j not in alphabet)
                out[i] = Move(z,ord(t[0]) if t else 0,ord(t[1]) if len(t)>1 else 0,l,d,missing)
            return len(options)
        except BaseException as exc:
            errors.append(exc)
            return 0

    @Report
    def report(v,n,q,label,price):
        try:
            k = key(*unpack(v),''.join(map(chr,q[:n])))
            assert k in targets
            hits.add((price,k,label))
        except BaseException as exc:
            errors.append(exc)

    lib.forward.argtypes = [ct.c_int,PH,PH,Supply,Report,PH,ct.c_int]
    lib.forward.restype = U
    headers = (H*16)(*(h.get(i,0) for i in range(16)))
    assert data.itemsize==ct.sizeof(H) and len(data)<2**31
    count = lib.forward(limit,headers,(H*65536)(*scores),supply,report,
                        (H*len(data)).from_buffer(data),len(data))
    if errors:
        raise errors[0]
    return hits,count


def prices(g,lib,band,total,right):
    h = {m:HEADER[m][band] for m in HEADER}
    assert h[2]<=h[1]
    start = approach(g,h)
    marker = 12+min(h[8]+13,h[4]+16)
    suffix = total-start-marker
    max_word = 12+max(h[4]+24,h[8]+13,h[13]+13,h[2]+3)
    left = suffix-2+max_word-right
    print('Band',band,'approach',start,'event',marker,'budgets',left,right,flush=True)
    dist,targets = reverse(g,h,right)
    print('Reverse states',len(dist),'queue and prefix pairs',len(targets),flush=True)
    hits,expanded = forward(lib,g,h,targets,left)
    print('Forward expansions',expanded,'contacts',len(hits),flush=True)
    needed = {k for p,k,x in hits}
    ends = defaultdict(list)
    for z,value in dist.items():
        if z[2:] in needed:
            ends[z[2:]].append((value,int.from_bytes(z[:2],'little')))
    values = []
    for p,k,x in sorted(hits):
        assert ends[k]
        for r,y in ends[k]:
            rebate = 12*((x>>4)==(y>>4))+h.get(x%16,0)*(x==y)
            joined = p+r-rebate
            print('Queue',decode(k),'prices',p,r,'rebate',rebate,'joined',joined)
            values.append(joined)
    assert min(values)==suffix
    print('Minimum',start,marker,suffix,'total',total,flush=True)


def verify():
    g = Edges()
    _,path = minimum(g.graph,'bits')
    assert path[8]==MARK and path[7][1]!=20 and path[9][1]!=20
    segments = [(e,m,b''.join(row[-1] for row in group))
                for (e,m),group in groupby(path,key=lambda x:x[1:3])]
    text = ''.join(row[0] for row in path)
    raw = b''.join(row[-1] for row in path)
    totals = [len(stream(v,segments)) for v in (8,10,27)]
    assert totals==[1517,1617,1685]
    for v in (8,10,27):
        render(text,raw,'L',v,segments)
    print('Witness verified at 8-L, 10-L, 27-L',totals,flush=True)
    with TemporaryDirectory() as folder:
        so = Path(folder)/'core_bits.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',str(Path(__file__).with_suffix('.cpp')),
             '-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        for band,right in enumerate((695,745,775)):
            prices(g,lib,band,totals[band],right)
    versions(text,raw,segments,totals)


def versions(text,raw,segments,totals):
    folder = Path('out/core-bits')
    folder.mkdir(parents=True,exist_ok=True)
    for level,want in zip('LMQH',(8,10,12,15),strict=True):
        v = next(i for i in range(1,41)
                 if capacity(i,level)>=totals[int(i>=10)+int(i>=27)])
        assert v==want
        png = render(text,raw,level,v,segments)
        (folder/f'{v}-{level}.png').write_bytes(png)
        print('Minimum',v,level,'previous capacity',capacity(v-1,level),
              'capacity',capacity(v,level),'verified')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
