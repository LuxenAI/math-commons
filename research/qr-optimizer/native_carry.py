"""Integer certificates for shifts at unrestricted reader lead."""
from fractions import Fraction
from functools import cache
from io import StringIO
from itertools import product
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_dot import pieces, advance
from native_limit import pages, table
from native_queue_bound import paired_floor
from optimize import capacity

ROOT = Path(__file__).resolve().parent
FLAGS = tuple(product((0,1),repeat=2))
DOT = ord('·')
LEFT, RIGHT = 576,697


def certificate(name,xb,yb):
    chars,labels,pre = {},{},{0:0}
    with (ROOT/f'native_carry_{name}.txt').open() as stream:
        a,b = map(int,next(stream).split())
        for line in stream:
            typ,*tokens = line.split()
            values = list(map(int,tokens))
            if typ=='p':
                p,w = values
                assert p not in pre
                pre[p] = w
            elif typ=='l':
                e,z,i,o,w = values
                assert ((e,z),i,o) not in labels and (i,o) in FLAGS
                labels[(e,z),i,o] = w
            else:
                assert typ=='v'
                first,second,*group = values
                for c in group:
                    assert c not in chars
                    chars[c] = first,second
    assert (len(chars),len(pre),len(labels))==(10404,369,119 if xb else 162)
    assert labels[(15,31),0,0]+chars[177][0]==b*(41+2*yb)-a*(41+2*xb)
    if name=='weights':
        assert (a,b,xb,yb)==(1776,4440,2,1)
    return a,b,chars,labels,pre


def prices(a,b,xb,yb):
    assert xb in (1,2) and yb in (1,2)

    def start(w,band):
        # One declaration plus the native segment header.
        return (24 if w==20 else 28)+2*band

    @cache
    def join(left,right):
        if not left or not right:
            return 0
        e,v = left
        f,w = right
        same = (v==20)==(w==20)
        x = start(w,xb) if same and (v==w or 31 in (v,w)) else 0
        y = (start(w,yb) if same else 12) if e==f else 0
        return b*y-a*x

    @cache
    def extend(prev,k):
        e,w = k
        if prev and w==31 and prev[1]!=20:
            w = prev[1]
        x = 13+start(w,xb)
        y = 13+start(w,yb)
        return (e,w),b*y-a*x-join(prev,k)
    return join,extend


def trim(rows):
    """Necessary conditions on scalar and prefix occurrence in a full shift."""
    assert len(rows)==167895
    while True:
        before = len(rows)
        for reverse in (False,True):
            chars = {0} if reverse else {0,177}
            prefixes = {0}
            while True:
                size = len(chars)+len(prefixes)
                for row in rows:
                    p,c,r,x,y = row[:5]
                    if reverse:
                        if r in prefixes and x in chars and y in chars:
                            prefixes.add(p)
                            chars.add(c)
                    elif p in prefixes and c in chars:
                        prefixes.add(r)
                        chars.update((x,y))
                if size==len(chars)+len(prefixes):
                    break
            rows = [z for z in rows if z[0] in prefixes and z[1] in chars
                    and z[2] in prefixes and z[3] in chars and z[4] in chars]
        if len(rows)==before:
            break
    print('Retained rules, nonzero scalars, prefix states',len(rows),len(chars)-1,len(prefixes))
    assert (len(rows),len(chars),len(prefixes))==(128960,8397,365)
    return rows


def changes(local,V,P,idx):
    """Group local rules by update of the two flags and largest queue change."""
    dual = {c for p,c,r,z,e,m,w in local if c and len(pages(m,w))>1}
    assert len(dual)==113 and ord('”') in dual and DOT not in dual
    def flag(c,i):
        return i if not c or c in dual else int(c==DOT)

    # Recover the character which a zero-head rule emits and consumes.
    special = {(p,r,e,m,w):c for p,c,r,z,e,m,w in local if p and c and c==z}
    empty = [(p,r,e,m,w) for p,c,r,z,e,m,w in local if not c]
    assert len(special)==len(empty)==15 and set(empty)==special.keys()
    assert [special[p,r,e,m,w] for p,r,e,m,w in empty if not r]==[ord('亥')]
    assert not flag(ord('亥'),1)
    assert all(r or z or not c for _,c,r,z,*_ in local)
    largest = {}
    rows = []
    for p,c,r,z,e,m,w in local:
        choices = pages(m,w)
        k = e,31 if len(choices)==2 else choices[0]
        x,y = z&65535,z>>16
        assert x or not y
        act = c or special[p,r,e,m,w]
        vals = []
        for i,o in FLAGS:
            u = flag(act,i)
            v = flag(y,flag(x,o)) if c else u
            d = P[r]-P[p]
            if c:
                d -= V[c][i]
                if x:
                    d += V[x][o]
                if y:
                    d += V[y][flag(x,o)]
            else:
                assert not z and p
            vals.append(d)
            if c or i==o:
                key = k,i,o,u,v
                largest[key] = max(largest.get(key,d),d)
        rows.append((p,c,r,x,y,idx[k],2 if act in dual else int(act==DOT),*vals))
    return dual,largest,rows


def prepare(local,name='weights',xb=2,yb=1,*,export=False):
    a,b,V,L,P = certificate(name,xb,yb)
    join,extend = prices(a,b,xb,yb)
    labels = sorted({s for s,_,_ in L})
    idx = {s:i for i,s in enumerate([None]+labels)}
    assert len(idx)==57

    @cache
    def H(s,i,o):
        return min(v-join(j,s) for (j,x,y),v in L.items() if (x,y)==(i,o))

    dual,largest,rows = changes(local,V,P,idx)
    print('Bands',xb,yb,'slope',Fraction(a,b),'weights',a,b,'terminal',H(None,0,0))
    for rev in (False,True):
        low = 1<<62
        count = 0
        for (k,i,o,u,v),d in largest.items():
            for s in idx:
                if rev or (s,i,o) in L:
                    n,w = extend(s,k)
                    inc = w-d+(H(n,i,o)-H(s,u,v) if rev else L[s,i,o]-L[n,u,v])
                    assert inc>=0,(s,k,i,o,u,v,d,rev,inc)
                    low = min(low,inc)
                    count += 1
        assert (len(largest),count,low)==(329,18753 if rev else 9681,0)
        print('Reverse' if rev else 'Forward','classes',len(largest),'checks',count,'minimum',low)
    assert loop(xb,yb)==Fraction(a,b)
    if name!='weights' and not export:
        return
    data = StringIO()
    print(idx[15,31],H(None,0,0),len(dual),*sorted(dual),file=data)
    for s in idx:
        for i,o in FLAGS:
            print(L.get((s,i,o),-999999999),H(s,i,o),file=data)
        for k in labels:
            n,w = extend(s,k)
            print(idx[n],w,file=data)
    for row in trim(rows):
        print(*row,file=data)
    return data.getvalue()


def loop(xb,yb):
    prefix,cycle,suffix = pieces()
    assert advance(prefix)==('·←',2) and advance(cycle,'·←')==('·←',2)
    assert advance(suffix,'·←')==('',3)
    aligned = [pages(m,w) for c,e,m,w in cycle]
    assert aligned==[(30,),(29,)]*6
    assert all(m==13 for c,e,m,w in cycle)
    turns = sum(u[1]!=v[1] for u,v in zip(cycle,cycle[1:]+cycle[:1]))
    assert turns==2
    x = 13*12+12*(28+2*xb)-6*(xb==0)
    y = 13*12+turns*(28+2*yb)
    print('Matched loop X Y',x,y)
    return Fraction(y,x)


def grid():
    old = new = 0
    for level in 'LMQH':
        pairs = []
        for v in range(2,41):
            x = capacity(v-1,level)+1
            earlier = paired_floor(x,391,1000,1000000)
            need = paired_floor(x,2,5,6365)
            assert need>=earlier
            for u in range(1,v):
                y = capacity(u,level)
                if u<10:
                    y += 3*(y//25)
                old += earlier<=y
                new += need<=y
                pairs.append((1-Fraction(4*u+17,4*v+17)**2,v,u,need-y))
        live = [q for q in pairs if q[-1]<=0]
        area,v,u,_ = max(live)
        larger = [q for q in pairs if q[0]>area]
        drop = max(s-t for _,s,t,_ in live)
        print(level,len(live),'of',len(pairs),'survive, drop ceiling',drop,
              'area ceiling',area,'at',v,'to',u,'larger savings excluded',len(larger))
        if level=='L':
            assert (v,u,drop,len(larger))==(39,25,14,481)
            assert min(larger,key=lambda q:q[-1])[1:]==(40,25,65)
    assert (old,new)==(903,789)
    print('Previous and new counts',old,new)
    for v,u,expected in ((39,24,9921),(40,25,10273)):
        x = capacity(v-1,'L')+1
        need = paired_floor(x,2,5,6365)
        assert need==expected
        print(v,'L needs X >=',x,'Y >=',need,'above',u,'L by',need-capacity(u,'L'))


def verify():
    local = list(table())
    data = prepare(local)
    prepare(local,'wide',2,2)
    prepare(local,'middle',1,1)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'carry'
        run(['g++','-O3','-std=c++17','-Wall','-Wextra',ROOT/'native_carry.cpp','-o',exe],check=True)
        result = check_output([exe,str(LEFT),str(RIGHT)],input=data,text=True)
    print(result,end='')
    assert (LEFT+RIGHT)*5==6365
    print('Disjoint residuals. 5 Y - 2 X >=',5*(LEFT+RIGHT))
    grid()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
