"""A lower bound for an isolated 81 61 change. See CORE.md."""
from collections import Counter, defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import combinations, groupby
import json
from pathlib import Path
from subprocess import check_output

from block_floor import END, START, catalogue, valid
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, offers
from projection import SET
from queue_cost import leads, read, turns

MARK = ('∥',20,8,b'\x81a')
FIRST = ('”',15,13,b'\xa1\xb1')


def js(rows):
    arg = json.dumps([(m,e,w.hex()) for m,e,w in rows]).encode()
    answers = check_output(['node','joint_floor.js'],input=arg)
    assignments,out = json.loads(answers)
    assert set(assignments)==SET|{0,1,170}
    return zip(rows,out,strict=True)


def labels(copies=None):
    # Enumerate the JS cells including the full Hanzi row ranges in joint_floor.js.
    req = [(8,0,bytes((a,b))) for a in (*range(0x81,0xa0),*range(0xe0,0xec))
           for b in range(0x40,0xfd) if b!=127 and (a,b)<=(0xeb,0xbf)]
    req += [(13,0,bytes((a,b))) for a in (*range(0xa1,0xab),*range(0xb0,0xfb))
            for b in range(0xa1,0xff)]
    native = set()
    for (m,_,w),c in js(req):
        if c and valid(c):
            assert len(c)==1
            native.add((c,m,w))
    old = set(catalogue())
    assert old<=native and len(native-old)==90 and {m for c,m,w in native-old}=={8}
    print('Native cells',len(native),'additional Kanji',len(native-old))
    # For a one- or two-byte JS Byte scalar, either both readers
    # agree on the aligned unit, or keep the discrepancy explicitly.
    req = [(4,e,bytes([a])) for e in SET-{2,25,26,30} for a in range(256)]
    req += [(4,e,bytes((a,b))) for e in (20,28,29)
            for a in range(128,256) for b in range(256)]
    shifted = set()
    extra = set()
    for (_,e,w),c in js(req):
        if not c or not valid(c) or len(c)!=1:
            continue
        if e==20:
            shifted.add((c,w))
        t = whole(e,w)
        if t==c:
            if copies is not None:
                copies[c].add((c,e,4,w))
            assert copyable(c,w)
        elif valid(t):
            assert len(t)==1 and len(w)==2
            extra.add((c,e,w))
        elif e==20:
            assert len(w)==2
            extra.add((c,e,w))
    counts = Counter(e for c,e,w in extra)
    print('Additional or differing Byte words',sorted(counts.items()))
    assert counts=={20:852,28:11,29:2}
    return native,shifted,extra


@cache
def copyable(c,w):
    return any(e>0 for e,m in offers(c,True).get(w,()))


def boundaries(native,shifted,extra):
    assert copyable(FIRST[0],FIRST[-1]) and not copyable(MARK[0],MARK[-1])
    singles = {(e,x):whole(e,bytes([x])) for x in range(256) for e in SET}
    starts = set()
    for c,m,x in native:
        assert x[0]>=128 and x[1]>=64 and not c.isascii()
        for e in SET:
            assert singles[e,x[1]]!=c
            if singles[e,x[0]]==c:
                starts.add((e,c,singles[e,x[1]]))
                assert m==13
        for e in (28,29,30):
            assert not valid(singles[e,x[0]])
    assert starts==START
    for c,e,x in extra:
        assert singles[e,x[0]]!=c and singles[e,x[1]]!=c
        assert not valid(singles[e,x[0]])
    for c,w in shifted:
        if len(w)==1:
            assert all(whole(20,bytes([a])+w)!=c for a in leads())
        else:
            assert singles[20,w[-1]]!=c and not valid(singles[20,w[0]])
    assert [(c,m) for c,m,x in native if len(c.encode())==3 and c.encode().endswith(x)]==[('亥',13)]
    assert [(c,m) for c,m,x in native if x[1]==0xe4 and c.encode()[-1]==x[0]]==[('比',8)]
    assert {(c,m) for c,m,x in native if x==b'\xe6\xaf'}=={('豈',8),('姣',13)}
    assert whole(26,b'\xe6\xaf\x94\xe4\xba\xa5')=='比亥'
    print('Opening options',sorted(starts),'endings',sorted(END))


class Graph:
    """At a JS character boundary keep (unfinished page, prefix, completed queue)."""

    def __init__(self,native,shifted,extra):
        self.active = set(AN)|{c for c,m,x in native}|{c for c,e,x in extra}
        assert not self.active.intersection('¦®')
        assert all(self.inactive(chr(i)) for i in range(0xff61,0xffa0))
        assert all(c in self.active for c,w in shifted if len(w)==2)
        self.forward = defaultdict(list)
        self.backward = defaultdict(set)
        self.words = defaultdict(set)
        self.characters = defaultdict(set)
        self.sjis = defaultdict(list)
        self.empty = defaultdict(list)
        self.einv = defaultdict(set)

        def add(c,e,m,x):
            if e in (20,25,26):
                self.words[e,c].add((m,x))
                self.characters[e,x].add(c)
            z = read(e,b'',x)
            if z is None:
                return
            t,r = z
            if z==(c,b''):
                assert copyable(c,x)
                return
            if r and e==20:
                assert len(t)==1 and self.inactive(t)
            if sum(map(self.inactive,t))>int(e==20 and bool(r)):
                return
            self.forward[c].append((e,m,x,t,r))
            self.backward[e if r else 0,r,t].add(c)

        for c,m,x in sorted(native):
            for e in sorted(SET):
                add(c,e,m,x)
        for c in AN:
            add(c,25,2,c.encode())
        for c,w in sorted(shifted):
            add(c,20,4,w)
        for c,e,w in sorted(extra):
            if e!=20:
                add(c,e,4,w)
        for a in leads():
            for b in range(256):
                x = bytes((a,b))
                y = whole(20,x)
                if len(y)==1 and valid(y):
                    self.sjis[y].append(x)
        for (e,c),forms in sorted(self.words.items()):
            if e==20:
                continue
            data = c.encode('utf-16-be' if e==25 else 'utf-8')
            for i in range(1,len(data)):
                p = data[:i]
                for m,w in sorted(forms):
                    z = read(e,p,w)
                    if z and z[0].startswith(c):
                        t,r = z[0][1:],z[1]
                        self.empty[e,p].append((c,e,m,w,t,r))
                        self.einv[e if r else 0,r,t].add((e,p,''))

    def inactive(self,c):
        return c not in self.active

    @cache
    def choices(self,a,p,c):
        if not c:
            return self.empty.get((a,p),())
        if not p:
            return [(c,*k) for k in self.forward.get(c,())]
        out = []
        for m,w in sorted(self.words.get((a,c),())):
            z = read(a,p,w)
            if z:
                out.append((c,a,m,w,*z))
        return out

    @cache
    def suffix(self,a,p,t):
        # Invert the output t and the new unfinished prefix p.
        out = {(0,b'',c) for c in self.backward.get((a,p,t),())}
        for e in ((a,) if p else (20,25,26)):
            if e==20:
                for data in self.sjis.get(t,()):
                    for c in self.characters.get((e,data[1:]+p),()):
                        out.add((e,data[:1],c))
            elif t:
                codec = 'utf-16-be' if e==25 else 'utf-8'
                data = t.encode(codec)+p
                stop = len(t[0].encode(codec))
                for n in (1,2):
                    k = len(data)-n
                    if 0<k<stop:
                        for c in self.characters.get((e,data[k:]),()):
                            out.add((e,data[:k],c))
        return out

    def previous(self,a,p,q):
        for i in range(min(len(q),2)+1):
            n = len(q)-i
            for e,r,c in self.suffix(a,p,q[n:]):
                yield e,r,c+q[:n]
        yield from self.einv.get((a,p,q),())

    def next(self,a,p,q):
        for c,e,m,w,t,r in self.choices(a,p,q[:1]):
            yield e if r else 0,r,q[1:]+t


def minimum(g,metric):
    # With at most one completed scalar, a repeated state can be dropped.
    def fee(a,h,e,m,w):
        if metric=='bytes':
            return len(w)
        if metric=='scalars':
            return 1
        if m==2:
            # Relax both packed modes to a free segment.
            return 12*(a!=e)
        return 12*(a!=e)+HEADER[m][2]*((a,h)!=(e,m))+(13 if m!=4 else 8*len(w))

    start = 15,13,b'','±',False
    dist = {start:fee(0,0,*FIRST[1:])}
    heap = [(dist[start],start)]
    prev = {}
    while heap:
        d,u = heappop(heap)
        if d!=dist[u]:
            continue
        a,h,p,q,hit = u
        if not q and not p:
            if not hit:
                continue
            path = []
            while u!=start:
                u,j = prev[u]
                path.append(j)
            path.append(FIRST)
            path.reverse()
            print('Single lead with an uncopyable word, minimum',metric,d)
            assert any((c,e,w)==('∥',20,b'\x81a') for c,e,m,w in path),path
            return d,path
        for c,e,m,w,t,r in g.choices(a if p else 0,p,q):
            if len(t)>1 or sum(map(g.inactive,t))!=int(e==20 and bool(r)):
                continue
            v = e,m,r,t,hit or not copyable(c,w)
            x = d+fee(a,h,e,m,w)
            if x<dist.get(v,10**9):
                dist[v] = x
                prev[v] = u,(c,e,m,w)
                heappush(heap,(x,v))
    raise AssertionError('No path')


def witness(path):
    groups = groupby(path,key=lambda x:x[1:3])
    segs = [(e,m,b''.join(x[-1] for x in cells)) for (e,m),cells in groups]
    prices = [len(stream(v,segs)) for v in (1,10,27)]
    assert prices==[1517,1617,1685]
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    assert len(text)==49 and len(raw)==94
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segs]))==text
    cpp = ''
    i = 0
    found = False
    for e,group in groupby(path,key=lambda x:x[1]):
        block = list(group)
        data = b"".join(w for c,a,m,w in block)
        if e==20 and data==MARK[-1]:
            assert len(cpp)==i+1 and text[i:i+2]=='∥‖'
            found = True
        cpp += whole(e,data)
        i += len(block)
    assert found and cpp==text
    assert MARK in path
    image = render(text,raw,'L',8,segs)
    out = Path('out/core')
    out.mkdir(exist_ok=True,parents=True)
    (out/'witness.png').write_bytes(image)
    (out/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (out/'segments.txt').write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs))
    print('Version 8-L PNG verified on both readers')
    print('Witness prices',prices,'text',text)
    print('Raw',raw.hex())


def key(a,p,q):
    return bytes([a,len(p)])+p+q.encode('utf-16-le')


def successors(g,u,back):
    a,p,q = u
    move = g.previous if back else g.next
    for v in ((q,) if p or len(q)<2 else set(turns(q,p))):
        for b,r,w in move(a,p,v):
            if not r and not w:
                continue
            if sum(map(g.inactive,w))!=int(b==20 and bool(r)):
                continue
            if not r and len(w)>1:
                w = min(turns(w,r))
            yield b,r,w


def layers(g,back):
    # Start just after the initial seed or just before the three last words.
    layer = [(0,b'',x) for x in (END if back else '±')]
    seen = {key(*u) for u in layer}
    for i in range(4 if back else 1,23 if back else 8):
        nxt = []
        for u in layer:
            for v in successors(g,u,back):
                k = key(*v)
                if k in seen:
                    continue
                if not back and v==(0,b'','∥'):
                    assert i==7
                seen.add(k)
                if i<(22 if back else 7):
                    nxt.append(v)
        layer = nxt
        print('Reverse' if back else 'Opening',i,'states',len(seen),flush=True)
    if not back:
        assert key(0,b'','∥') in seen
    return seen


def subsets(reverse):
    # Every surviving character from a current queue occurs in a target
    # queue with at least that multiplicity. Disregard order entirely.
    valid = {''}
    bylen = defaultdict(list)
    for k in reverse:
        q = k[2+k[1]:].decode('utf-16-le')
        v = ''.join(sorted(q))
        if v not in valid:
            valid.add(v)
            bylen[len(v)].append(v)
    largest = max(bylen)
    for n in range(largest,1,-1):
        for x in bylen.pop(n):
            for i in range(n):
                v = x[:i]+x[i+1:]
                if v not in valid:
                    valid.add(v)
                    bylen[n-1].append(v)
    print('Reverse submultisets',len(valid),'largest size',largest,flush=True)
    return valid,largest


def disjoint(g,reverse):
    yes,largest = subsets(reverse)

    def possible(q,remaining):
        n = len(q)-remaining
        if n<=0:
            return True
        if n>largest:
            return False
        if n==1:
            return any(c in yes for c in q)
        u = sorted(c for c in q if c in yes)
        return len(u)>=n and any(''.join(x) in yes for x in combinations(u,n))

    layer = [(0,b'','‖')]
    seen = {key(*layer[0])}
    assert seen.isdisjoint(reverse)
    for i in range(1,18):
        remaining = 17-i
        nxt = []
        for u in layer:
            for v in successors(g,u,False):
                k = key(*v)
                if k in seen:
                    continue
                assert k not in reverse,(i,v)
                if remaining and possible(v[2],remaining):
                    seen.add(k)
                    nxt.append(v)
        print('Forward',i,'retained',len(seen),'new',len(nxt),flush=True)
        layer = nxt
    assert len(seen)==465930
    print('Disjoint through 39 suffix steps. Minimum through the marked block',1+7+1+40)


def verify():
    data = labels()
    boundaries(*data)
    g = Graph(*data)
    for metric,want in (('scalars',49),('bytes',94),('bits',1685)):
        value,path = minimum(g,metric)
        assert value==want
    witness(path)
    assert len(layers(g,False))==3844
    reverse = layers(g,True)
    assert len(reverse)==677638
    g.suffix.cache_clear()
    disjoint(g,reverse)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
