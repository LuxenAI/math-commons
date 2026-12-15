"""Queue transitions on audited individual QR units."""
from collections import defaultdict
from itertools import chain
from mappings import SINGLE,CYCLES,shared_hanzi,units,clean


def index(entries):
    d = defaultdict(list)
    for v in entries:
        d[v[0][0]].append(v)
    return d


def cjk(old,labels,codec,rev):
    return index((x[::rev],y[::rev],labels[c,x],c=='·' and codec is shared_hanzi)
                 for c,words in old.items() if (y:=codec(c)) and len(y)==2 for x in words)


def singleton_pages(old,labels,cycles):
    choices = defaultdict(list)
    for c,words in old.items():
        for e,y in units(c).items():
            if len(y)!=1:
                continue
            z = cycles.get(e,())
            for x in words:
                mark = len(x)==1 and x!=y and x[0] in z and y[0] in z
                choices[e].append((x,y,labels[c,x],mark))
    assert choices.keys()=={3,*SINGLE,20,26,28,29}
    return {e:index(opts) for e,opts in choices.items()}


def byte_tables(old,labels,e,rev):
    options = []
    for c,words in old.items():
        y = units(c).get(e)
        if not y:
            continue
        if len(y)==1:
            assert e==20 or ord(c)<128
        else:
            assert e==26 or len(y)==2
            options.extend((x[::rev],y[::rev],labels[c,x],False) for x in words)
    if e==26:
        for j in range(128,2048):
            c = chr(j)
            if c not in old and clean(c):
                x = c.encode()[::rev]
                options.append((x,x,1<<26,False))
    return index(options)


def merged(m,k,l):
    return m & l or l,k+int(bool(m & l))


def edges(v,table,budget,skip=False):
    r,m,k,f = v
    if r:
        for x,y,l,b in table.get(r[0],()):
            p,j = merged(m,k,l)
            if j<=budget and (z:=r+y).startswith(x):
                if skip and x==b'\xa1\xec' and y==b'\xa7' and k==3 and not m&l:
                    continue
                yield z[len(x):],p,j,b or f


def close(front,table,budget,skip=False):
    todo = list(front)
    seen = set()
    while todo:
        for w in edges(todo.pop(),table,budget,skip):
            if w not in seen:
                seen.add(w)
                todo.append(w)
    return seen


def finished(row):
    return any(not r and f for r,m,k,f in row)
