"""Exact declared plans on all mixed native inputs, with unrestricted lead."""
from functools import cache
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


def declared(text,data):
    result = tuple(shortest(text,data,b) for b in range(3))
    assert all(result) or not any(result)
    return result if result[0] else None
