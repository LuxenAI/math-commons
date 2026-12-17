"""Full-queue recomputation and independent small cuts for the carry proof."""
from collections import defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import product
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from mappings import SHARED, HANZI
from native_limit import table

ROOT = Path(__file__).resolve().parent
FLAGS = tuple(product(range(2),repeat=2))
DUAL = {ord(c) for c in SHARED.keys() & HANZI.keys()}
DOT = ord('·')
START = (0,(177,),(15,31),0)
END = (0,(),None,0)
LEFT, RIGHT = 290, 350


def flag(i,c):
    return i if c in DUAL else int(c==DOT)


def read(path,a0,b0):
    values,labels,prefixes = {},{},{0:0}
    with path.open() as file:
        assert tuple(map(int,next(file).split()))==(a0,b0)
        for line in file:
            kind,*fields = line.split()
            a,b,*rest = map(int,fields)
            if kind=='p':
                prefixes[a] = b
            elif kind=='l':
                i,o,z = rest
                labels[(a,b),i,o] = z
            else:
                assert kind=='v'
                for c in rest:
                    values[c] = a,b
    assert (len(values),len(labels),len(prefixes))==(10404,119,369)
    return values,labels,prefixes


def trim(rows):
    # Independently project symbols and prefixes as distinct signed atoms.
    edges = {((c,-p),(t&65535,t>>16,-r)) for p,c,r,t,*_ in rows}
    while True:
        before = len(edges)
        for reverse in (True,False):
            live = {0} if reverse else {0,177}
            while True:
                old = len(live)
                for x,y in edges:
                    a,b = (y,x) if reverse else (x,y)
                    if live.issuperset(a):
                        live.update(b)
                if len(live)==old:
                    break
            edges = {(x,y) for x,y in edges if live.issuperset(x+y)}
        if len(edges)==before:
            return edges


def audit(rows,data,wide=False,bias_path=None,trim_right=0,*,both=False,clip=100,flag_price=False):
    adj = 2 if both else 0
    if both:
        assert not wide
        name,a0,b0,shrink,terminal = 'middle',2664,6364,2,-23327
    elif wide:
        name,a0,b0,shrink,terminal = 'wide',1903,4671,0,29198
    else:
        name,a0,b0,shrink,terminal = 'weights',1776,4440,2,-2542
    values,labels,pre = read(ROOT/f'native_carry_{name}.txt',a0,b0)

    def score(x,y):
        return b0*y-a0*x


    @cache
    def join(prev,cell):
        if prev is None or cell is None:
            return 0
        e,v = prev
        k,w = cell
        pages = lambda s: {s} if s!=31 else {29,30}
        x = 28 if v==w==20 else 32 if pages(v)&pages(w) else 0
        y = 12*(e==k)
        if e==k and (v==20)==(w==20):
            y += (16 if w==20 else 20)-shrink
        return score(x-adj if x else 0,y)


    @cache
    def extend(prev,k):
        e,w = k
        new = (e,prev[1]) if w==31 and prev and prev[1] in (29,30) else k
        alone = score(41-adj,41-shrink) if w==20 else score(45-adj,45-shrink)
        return new,alone-join(prev,k)


    names = [None]+sorted({k for k,_,_ in labels})
    ids = {k:n for n,k in enumerate(names)}

    @cache
    def H(k,i,o):
        return min(val-join(last,k) for (last,u,v),val in labels.items() if (i,o)==(u,v))

    def D(p,q,i):
        value = pre[p]
        for c in q:
            value += values[c][i]
            i = flag(i,c)
        return value,i

    def adjustment(rev,state):
        p,q,k,i = state
        d,o = D(p,q,i)
        return d+H(k,i,o) if rev else -d-labels[k,i,o]

    assert len(DUAL)==113 and ord('”') in DUAL
    assert flag(0,ord('”'))==0 and flag(0,177)==0
    assert score(45-adj,45-shrink)+adjustment(False,START)==0
    assert adjustment(True,END)==terminal
    source = iter(data.splitlines())
    def record():
        return tuple(map(int,next(source).split()))

    assert record()==(ids[15,31],adjustment(True,END),113,*sorted(DUAL))
    for last in names:
        for i,o in FLAGS:
            assert record()==(labels.get((last,i,o),-999999999),H(last,i,o))
        for k in names[1:]:
            new,w = extend(last,k)
            assert record()==(ids[new],w)
    # Recover the JS scalar independently, using its native mode and bytes.
    spelling = {}
    for p,c,r,t,e,m,w in rows:
        if c:
            assert spelling.setdefault((m,w),c)==c
    matched = {(p,r,e,m,w) for p,c,r,t,e,m,w in rows if p and c and c==t}
    empty = {(p,r,e,m,w) for p,c,r,t,e,m,w in rows if not c}
    assert matched==empty and len(empty)==15
    assert {spelling[m,w] for p,r,e,m,w in empty if not r}=={ord('亥')}
    assert flag(1,ord('亥'))==0

    retained = trim(rows)
    limits = {}
    forward,backward = defaultdict(set),defaultdict(set)
    checks = kept = 0
    for p,c,r,t,e,m,w in rows:
        x,y = t&65535,t>>16
        out = tuple(u for u in (x,y) if u)
        real = spelling[m,w]
        assert c or not out
        page = 20 if m==8 else 30 if real==DOT else 31 if real in DUAL else 29
        cell = e,page
        selected = ((c,-p),(x,y,-r)) in retained
        if selected:
            kept += 1
            raw = record()
            op = 2 if real in DUAL else int(real==DOT)
            assert raw[:7]==(p,c,r,x,y,ids[cell],op)
            forward[p,c].add((r,out,cell,real))
            backward[r,out].add((p,c,cell,real))
        # A dual tail allows the earlier carried value to reach the end.
        tails = ((),(177,8221),(DOT,8221)) if c else ((),)
        for i,tail in product((0,1),tails):
            before,o = D(p,(c,)+tail if c else (),i)
            u = flag(i,real)
            after,v = D(r,tail+out,u)
            if selected:
                assert raw[7+2*i+o]==after-before
            key = cell,i,o,u,v
            limits[key] = max(limits.get(key,-10**15),after-before)
            checks += 1
    assert next(source,None) is None and kept==128960
    print('Direct queue checks',checks,'retained rules',kept,'matched continuations',len(empty))
    for rev in (False,True):
        low = 10**15
        n = 0
        for (cell,i,o,u,v),delta in limits.items():
            for last in names:
                if not rev and (last,i,o) not in labels:
                    continue
                new,w = extend(last,cell)
                diff = H(new,i,o)-H(last,u,v) if rev else labels[last,i,o]-labels[new,u,v]
                low = min(low,w+diff-delta)
                n += 1
        print('Reverse' if rev else 'Forward','classes',len(limits),'checks',n,'minimum',low)
        assert low>=0

    def edges(rev,residual):
        p,q,i = residual
        if not rev:
            for r,out,k,c in forward[p,q[0] if q else 0]:
                yield (r,q[1:]+out,flag(i,c)),k
        else:
            for m in range(max(0,len(q)-2),len(q)+1):
                for r,c,k,real in backward[p,q[m:]]:
                    if not c and m:
                        continue
                    prior = (c,)+q[:m] if c else ()
                    for j in (0,1):
                        if flag(j,real)==i:
                            yield (r,prior,j),k

    def admissible(rev,s):
        # Independently test the C++ fixed-depth filters in breadth-first order.
        frontier = {s}
        for _ in range(5 if rev else 7):
            if any(not p and (not rev or not i) for p,q,i in frontier):
                return True
            frontier = {t for u in frontier for t,k in edges(rev,u)}
            if not frontier:
                return False
        return True

    extra = []
    if bias_path is not None:
        extra.append(bias_path)
        with bias_path.open(encoding='ascii') as inp:
            den = int(next(inp))
            values_by_id = dict(tuple(map(int,line.split())) for line in inp)

    def bias(p,q,i):
        if bias_path is None:
            return 0
        if flag_price:
            j = i
            z = 0
            for c in q:
                z += values_by_id.get(1476+2*c+j,0)
                j = flag(j,c)
            z += values_by_id.get(4*p+2*i+j,0)
        else:
            z = values_by_id.get(-p,0)+sum(values_by_id.get(c,0) for c in q)
        return max(-clip*b0,min(clip*b0,z//den))

    cut = set()
    report = []
    for rev in (False,True):
        start = END if rev else START
        limit = b0*RIGHT-trim_right if rev else b0*LEFT
        price = adjustment(True,start) if rev else 0
        dist = {start:price}
        todo = [(price,start)]
        while todo:
            cost,u = heappop(todo)
            if dist[u]<cost:
                continue
            p,q,last,i = u
            if rev:
                assert (p,q) not in cut
            else:
                assert p or q
            for (r,new,j),k in edges(rev,(p,q,i)):
                after,bits = extend(last,k)
                v = r,new,after,j
                w = bits+adjustment(rev,v)-adjustment(rev,u)
                assert w>=0
                move = bias(r,new,j)
                window = limit-move if rev else limit+move
                if rev:
                    assert w+move>=bias(p,q,i)
                if rev and cost+w>=window:
                    continue
                if not admissible(rev,(r,new,j)):
                    continue
                if cost+w>=window:
                    cut.add((r,new))
                elif cost+w<dist.get(v,window):
                    dist[v] = cost+w
                    heappush(todo,(cost+w,v))
        name = 'Reverse' if rev else 'Forward'
        report.append(f'{name} {limit} labels {len(dist)} visits {len(dist)} maximum lead '
                      f'{max(len(s[1]) for s in dist)}')
        if not rev:
            report.append(f'Crossing fingerprints {len(cut)}')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'carry'
        assert 0<=trim_right<b0
        options = [f'-DTRIM_RIGHT={trim_right}'] if trim_right else []
        if flag_price:
            assert clip==255 and bias_path is not None
            options.append('-DFLAG_PRICE')
        elif clip!=100:
            options.append(f'-DCUT_RADIUS={clip}')
        run(['g++','-std=c++17','-O2',f'-DPRICE_SCALE={b0}',*options,
             ROOT/'native_carry.cpp','-o',exe],check=True)
        result = check_output([exe,str(LEFT),str(RIGHT),*extra],text=True,input=data)
    assert report==result.splitlines(),(report,result)
    print('Small cuts agree, using full residuals in Python')
    print(result,end='')


def verify():
    from native_carry import prepare
    rows = list(table())
    audit(rows,prepare(rows))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
