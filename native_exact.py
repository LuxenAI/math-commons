"""Exact declared plans on all mixed native inputs, with unrestricted lead."""
from functools import cache, lru_cache
from itertools import groupby

from block_floor import step
from joint_floor import whole
from optimize import HEADER, Plan
from projection import SET


@cache
def readings(word,prefix):
    if prefix:
        item = step(prefix,word)
        return ((26,*item),) if item else ()
    out = []
    for e in sorted(SET):
        if e==26:
            item = step(b'',word)
            if item:
                out.append((26,*item))
        else:
            t = whole(e,word)
            if 1<=len(t)<=2 and '\ufffd' not in t and not any(c.isascii() for c in t):
                out.append((e,t,b''))
    return tuple(out)


def shortest(text,data,band,*,aligned=False):
    """One layer per JS character, keyed by C++ position and segment state."""
    frontier = {(0,b'',0,0):(0,None)}
    parents = []
    for i,(mode,_,w) in enumerate(data,1):
        nxt = {}
        for key,(cost,_) in frontier.items():
            j,prefix,last,old = key
            for e,delta,r in readings(w,prefix):
                if not text.startswith(delta,j):
                    continue
                k = j+len(delta)
                if k<i or (aligned and (k!=i or r)):
                    continue
                if r and (k==len(text) or not text[k].encode().startswith(r)):
                    continue
                # Kanji always beats Byte on 20. For Hanzi consider
                # both modes on 29. No other assignment admits Byte.
                for m in ((13,4) if mode==13 and e==29 else (mode,)):
                    price = cost+12*(e!=last)+HEADER[m][band]*((last,old)!=(e,m))
                    price += 16 if m==4 else 13
                    after = k,r,e,m
                    if after not in nxt or price<nxt[after][0]:
                        nxt[after] = price,key
        if not nxt:
            return None
        parents.append(nxt)
        frontier = nxt
    ends = [key for key in frontier if key[:2]==(len(data),b'')]
    if not ends:
        return None
    key = min(ends,key=lambda z:frontier[z][0])
    bits = frontier[key][0]
    rev = []
    for (_,_,word),layer in zip(reversed(data),reversed(parents),strict=True):
        rev.append((*key[2:],word))
        key = layer[key][1]
    segments = tuple((e,m,b''.join(w for _,_,w in run))
                     for (e,m),run in groupby(reversed(rev),lambda row:row[:2]))
    return Plan(bits,segments)


@lru_cache(maxsize=8192)
def _choices(word,prefix,mode,first):
    # Only the first complete C++ character is fixed by this cache key.
    # Empty emissions and unfinished UTF-8 prefixes are still possible.
    entries = []
    for e,delta,r in readings(word,prefix):
        if delta and delta[0]!=first:
            continue
        for m in ((13,4) if mode==13 and e==29 else (mode,)):
            pay = 16 if m==4 else 13
            h0,h1,h2 = HEADER[m]
            entries.append((e,m,len(delta),delta[1:],r,pay,h0,h1,h2))
    return tuple(entries)


def declared(text,data):
    """Traverse each reachable edge once. Preserve all three independent tie orders."""
    # A label holds three prices, three parent references and its assignment
    # and mode. Reachability and the order of first insertions ignore prices.
    frontier = {(0,b'',0,0):(0,0,0)}
    n = len(text)
    for i,(mode,_,w) in enumerate(data,1):
        nxt = {}
        for (j,prefix,last,old),parent in frontier.items():
            first = text[j] if j<n else ''
            for e,m,size,second,r,pay,h0,h1,h2 in _choices(w,prefix,mode,first):
                k = j+size
                if k<i or (second and not text.startswith(second,j+1)):
                    continue
                if r and (k==n or not text[k].encode().startswith(r)):
                    continue
                if e==last and m==old:
                    a,b,c = parent[0]+pay,parent[1]+pay,parent[2]+pay
                else:
                    z = pay if e==last else pay+12
                    a,b,c = parent[0]+z+h0,parent[1]+z+h1,parent[2]+z+h2
                key = k,r,e,m
                prior = nxt.get(key)
                if prior is None:
                    nxt[key] = [a,b,c,parent,parent,parent,e,m]
                else:
                    if a<prior[0]:
                        prior[0],prior[3] = a,parent
                    if b<prior[1]:
                        prior[1],prior[4] = b,parent
                    if c<prior[2]:
                        prior[2],prior[5] = c,parent
        if not nxt:
            return None
        frontier = nxt

    ends = [p for (k,r,e,m),p in frontier.items() if k==len(data) and not r]
    if not ends:
        return None

    def result(band):
        p = min(ends,key=lambda t:t[band])
        value = p[band]
        chunks = []
        e,m = 0,0
        run = []
        for _,_,word in reversed(data):
            if e!=p[6] or m!=p[7]:
                if run:
                    chunks.append((e,m,b''.join(reversed(run))))
                e,m = p[6],p[7]
                run = []
            run.append(word)
            p = p[3+band]
        if run:
            chunks.append((e,m,b''.join(reversed(run))))
        return Plan(value,tuple(reversed(chunks)))
    return tuple(result(b) for b in range(3))
