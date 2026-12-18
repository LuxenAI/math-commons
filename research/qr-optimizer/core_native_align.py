"""Declared JS boundaries for a native or mixed native and ASCII automatic stream."""
from collections import Counter, defaultdict

from block_floor import valid
from core_floor import js
from joint_floor import whole
from optimize import AN
from projection import SET
from source_eci import single


def native():
    req = [(13,0,bytes((a,b))) for a in (*range(0xa1,0xab),*range(0xb0,0xfb))
           for b in range(0xa1,0xff)]
    req += [(8,0,bytes((a,b))) for a in (*range(0x81,0xa0),*range(0xe0,0xec))
            for b in range(0x40,0xfd) if b!=127 and (a,b)<=(0xeb,0xbf)]
    auto = set()
    declared = defaultdict(set)
    for (m,_,w),c in js(req):
        if not c or not valid(c):
            continue
        assert len(c)==1
        declared[c].add(w)
        if single(32 if m==13 else 20,w)==c:
            auto.add((c,w))
    alphabet = {c for c,_ in auto}
    assert (len(alphabet),len(auto))==(10416,13989)
    assert sum(map(len,declared.values()))==14079
    assert not alphabet.intersection(AN+'\ufeff')
    assert all(min(w)>=0x40 and single(3,w[:1])!=c for c,w in auto)
    assert whole(26,b'\xef\xbb\xbf')=='\ufeff'
    print('Automatic scalars and words, declared JS native words',
          len(alphabet),len(auto),sum(map(len,declared.values())))
    return auto,{c:declared[c] for c in alphabet}


def add_bytes(declared,*,ascii_words=False):
    # joint_floor.js checks aliases 0, 1 and 170 and unsupported Byte labels.
    pages = SET-{2,25,26,30}
    counts = Counter()
    singles = {}
    for (_,e,w),c in js([(4,e,bytes([b])) for e in sorted(pages) for b in range(256)]):
        assert len(c)==1
        singles[e,w[0]] = c
        if c in declared:
            declared[c].add(w)
    req = [(4,e,bytes([a,b])) for e in (20,28,29)
           for a in range(128,256) for b in range(256)]
    for (_,e,w),c in js(req):
        if not c or not valid(c):
            continue
        if len(c)>1:
            assert c==singles[e,w[0]]+singles[e,w[1]]
            counts[e] += 1
        elif c in declared:
            declared[c].add(w)
    assert counts=={20:9954,29:96}
    for c,words in declared.items():
        words.add(c.encode())
        assert all(1<=len(w)<=3 for w in words)
    print('Split two-scalar strings per page',sorted(counts.items()))
    assert sum(map(len,declared.values()))==34868+95*ascii_words
    print('Distinct declared pairs on the shared alphabet',sum(map(len,declared.values())))


def reverse(auto,declared,*,ascii_words=False):
    # Compare the raw suffixes of both routes for the same already
    # scanned text suffix. The declared side has an extra prefix p.
    ways = [(c,x,y) for c,x in sorted(auto) for y in sorted(declared[c])]
    assert all(not x.endswith(y) for c,x,y in ways if len(y)<len(x))
    starts = [(c,x,y) for c,x,y in ways if len(y)>len(x) and y.endswith(x)]
    assert starts==[('亥',b'\xba\xa5',b'\xe4\xba\xa5')]
    print('Sole unequal rightmost pair',starts)
    queue = [b'']
    seen = set(queue)
    arcs = []
    for p in queue:
        for c,x,y in ways:
            if not (y+p).endswith(x):
                continue
            r = (y+p)[:-len(x)]
            if not p and not r:
                continue
            assert r,(p,c,x,y)
            arcs.append((p,c,x,y,r))
            if r not in seen:
                seen.add(r)
                queue.append(r)
    assert len(seen)==(19 if ascii_words else 16) and max(map(len,seen))==3
    print('Reachable residuals excluding empty',sorted(p.hex() for p in seen if p))
    assert len(arcs)==(29 if ascii_words else 26)
    assert all(p for p,c,x,y,r in arcs if c.isascii())
    print('Transitions, returns to empty',len(arcs),0)


def check():
    auto,declared = native()
    add_bytes(declared)
    reverse(auto,declared)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
