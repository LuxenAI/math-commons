"""Sharp cyclic prices at every fixed native lead, including the middle dot."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

from mappings import PLAIN
from native_even import cycle
from native_limit import baseline, charge, pages, table
from native_period import components
from native_three import DOT, RULES, partition
from optimize import HEADER
from source_eci import single

MARK = 30,13,(30,)
RING = '←∩℃⊥￥＄'
X1 = (81,86,90)
Y1 = tuple(F(n,6) for n in (212,216,220))
UNIT_X = (385,410,430)
UNIT_Y = (291,314,334)


def ratio(q,i,j):
    assert q>=1 and (i,j) in RULES
    if q==1:
        return F(UNIT_Y[j],UNIT_X[i])
    k,odd = divmod(q,2)
    return (k*Y1[j]+13*odd)/(k*X1[i]+odd*(13+(i==0)))


def recurrent(local):
    # A constant completed lead forces one output per input word. If a
    # prefix persists, every completed UTF-8 scalar in the cycle uses 2 bytes.
    pending = set()
    arcs = []
    raw = {}
    for p,c,r,t,e,m,w in local:
        if not c or not 0<t<65536:
            continue
        if p and r and len(chr(c).encode())==len(chr(t).encode())==2:
            pending.add((p,c,r,t))
        if not p and not r:
            arcs.append((c,t,e,m))
            raw[c,m] = w
        if not p:
            assert not r
    sizes = []
    while pending:
        sizes.append(len(pending))
        start = {(p,c) for p,c,r,t in pending}
        end = {(r,t) for p,c,r,t in pending}
        # A prefix advances one cell whereas the scalar advances q cells.
        ps = {p for p,_ in start} & {r for r,_ in end}
        cs = {c for _,c in start} & {t for _,t in end}
        pending = {(p,c,r,t) for p,c,r,t in pending if p in ps and r in ps and c in cs and t in cs}
        assert len(pending)<sizes[-1]
    print('Persistent UTF-8 candidates',sizes+[0])
    chars = {c for c,t,e,m in arcs}
    groups = components(chars,arcs)
    loops = [a for a in arcs if groups[a[0]]==groups[a[1]]]
    assert len(chars)==10404 and set(a for a in loops if DOT in a[:2])=={(DOT,DOT,30,13)}
    print('Symbols, arcs, recurrent arcs',len(chars),len(arcs),len(loops))
    return groups,[(c,t,(e,m,pages(m,raw[c,m]))) for c,t,e,m in loops if c!=DOT]


def classify(local,groups,rows):
    rank,_,_ = partition(local)
    active = {groups[c] for c,t,k in rows if k==(30,13,(29,))}
    classes = defaultdict(set)
    for c,t,k in rows:
        assert groups[c]==groups[t]
        live = groups[c] in active
        classes[live].add((k,rank(t)-rank(c) if live else 0))
    print('Active components and symbols',len(active),sum(z in active for z in groups.values()))
    assert len(active)==5 and sum(z in active for z in groups.values())==21
    # Bound changes within a page on each strand of the strict alphabet.
    charged = {20:13,25:8,28:8,29:8,30:8}
    assert {k[0] for c,t,k in rows}==set(charged)
    for page,mode in charged.items():
        edges = [(c,t,int(m==mode)) for c,t,(e,m,_) in rows if e==page]
        h = defaultdict(int)
        for _ in range(3):
            for c,t,z in edges:
                h[t] = max(h[t],h[c]+z)
        assert max(h.values())<=2 and all(h[t]>=h[c]+z for c,t,z in edges)
    return sorted((k,int(live),d) for live in classes for k,d in classes[live])


def price(i,j,labels):
    # Start immediately after a dot, include the dot following the gap.
    last = (30,13,0)
    row = ((last,0),)
    x = y = 0
    for e,m,p in (*labels,MARK):
        a,row = baseline(i,row,m,p)
        b,last = charge(j,last,e,m)
        x += 13+a
        y += 13+b
    assert last==(30,13,0) and row==((last,0),)
    return x,y


def certificate(classes,i,j):
    r0,r3,r5 = [ratio(q,i,j) for q in (2,3,5)]
    a,b,_ = RULES[i,j]
    assert r0==F(a,b) and r0<r5<r3
    x1,y1 = X1[i],Y1[j]
    x2,y2 = x1+13+(i==0),y1+13
    assert r3==y2/x2 and r5==(y2+y1)/(x2+x1)
    for g in (1,2):
        for block in product(classes,repeat=g):
            labels,live,delta = zip(*block)
            x,y = price(i,j,labels)
            jump = F(sum(delta),sum(live) or 1)
            for r in (r0,r3):
                ref = y1-r*x1 if g==1 else y2-r*x2
                assert y-r*x>=ref+(y1-26)*jump,(block,r)
    # A gap of at least three implies q>=4, so the worst possible
    # reference ratio is r5. A mode change already pays a shifted header.
    hx = 12+HEADER[13][i]
    assert HEADER[8][j]+HEADER[13][j]-(j==0)>r5*(24+HEADER[8][i]+HEADER[13][i])
    assert 52*(1-r5)>2*hx*r5
    # Strict words without dots, including the q=1 case.
    assert UNIT_Y[j]==10*(13+(HEADER[13][j]+HEADER[8][j])//2)+24-3*(j==0)
    assert UNIT_X[i]==10*(25+(HEADER[13][i]+HEADER[8][i])//2)-5*(i==0)
    assert ratio(1,i,j)<F(13,14)
    strict = F(26+HEADER[8][j]+HEADER[13][j]-(j==0),26+24+HEADER[8][i]+HEADER[13][i])
    assert strict>r3
    print('Bands',i,j,'lead 1',ratio(1,i,j),'even',r0,'lead 3',r3,'lead 5',r5)


def period(q):
    if q==1:
        return cycle('圉')
    k,odd = divmod(q,2)
    rows = []
    for c in RING:
        for z in ('·'+c)*k+c*odd:
            rows.append((z,28 if z=='℃' else 30,13,PLAIN[z]))
    return rows


def witness(q):
    rows = period(q)
    assert all(single(e,w)==rows[(i+q)%len(rows)][0] for i,(c,e,m,w) in enumerate(rows))
    for c,e,m,w in rows:
        assert pages(m,w)==((20,) if m==8 else (30,) if c=='·' else (29,))
    for (i,j) in RULES:
        x = y = 0
        for offset,band in ((0,i),(1,j)):
            labels = [(e if offset else pages(m,w)[0],m) for c,e,m,w in rows]
            cost = len(rows)*13
            for u,(e,m) in enumerate(labels):
                prev = labels[u-1]
                cost += 12*(prev[0]!=e)
                if prev!=(e,m):
                    cost += HEADER[m][band]
                    if band==0 and (e,m)==(29,13) and labels[(u+1)%len(rows)]!=(e,m):
                        cost -= 1
            if offset:
                y = cost
            else:
                x = cost
        assert F(y,x)==ratio(q,i,j),(q,i,j,x,y)


def verify():
    local = list(table())
    groups,rows = recurrent(local)
    classes = classify(local,groups,rows)
    print('Transition classes, tests per band',len(classes),2*(len(classes)**2+len(classes)))
    for i,j in RULES:
        certificate(classes,i,j)
    for q in range(1,65):
        witness(q)
    print('Attaining periods checked at leads 1 through 64')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
