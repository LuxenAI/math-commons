"""Whole-symbol expanded cost bound with active characters. See ACTIVE_FLOOR.md."""
from collections import defaultdict, deque
from fractions import Fraction
from itertools import product

from block_floor import catalogue, sjis_leads, step, valid, whole
from count_floor import DOT, WORD, bytes_check
from mappings import HANZI, SHARED
from optimize import AN, HEADER
from projection import SET


M = 11
HALF = 0
DROP = 2
A = 13*(2*M+DROP)
B = (A+DROP+55*M,A+60*M,A+64*M)
# Distinguish the inactive halfwidth singletons on assignment 20.
I = ('half',)


def build():
    words = [(c,m,x) for c,m,x in catalogue() if m==8 or c==DOT or c in HANZI]
    assert len(words)==6872+7104+1
    active = {c for c,m,x in words}|set(AN)
    groups = defaultdict(set)
    edges = set()

    def edge(src,tail,cap):
        edges.add((src,tuple(tail),cap))

    def group(src,key,extra=(),cap=M):
        if key in groups:
            edge(src,(key,*extra),cap)

    prefix26 = set()
    high25 = set()
    for c in active:
        if c.isascii():
            continue
        b = c.encode()
        groups[26,b[-1]].add(c)
        if len(b)==3:
            groups[26,b[-2:]].add(c)
        prefix26.update(b[:i] for i in range(1,len(b)))
        groups[25,ord(c)%256].add(c)
        high25.add(ord(c)//256)
    # An odd UTF-16 offset after a native dot would leave A4 next.
    assert WORD[-1] not in high25 and whole(25,WORD) not in active
    leads = sjis_leads()
    for p in leads:
        for a in range(128,256):
            d = whole(20,bytes([p,a]))
            if d in active:
                groups[20,a].add(d)
    for key,chars in groups.items():
        for d in chars:
            edge(key,d,0)
    for b in range(0xa1,0xe0):
        group((I,b),(20,b),cap=HALF)

    for c,m,x in words:
        a,b = x
        # Ordinary direct substitutions and splitting single-byte pages.
        for e in SET-{20,25,26}:
            y = whole(e,x)
            if not set(y)<=active:
                continue
            if e==30 and m==13:
                edge(c,y,0 if c in SHARED else -DROP)
            else:
                edge(c,y,0 if c==DOT else M)
            if e!=30 and m==13 and c!=DOT:
                dot = whole(e,WORD)
                if set(dot)<=active:
                    edge(c,y+dot,-DROP)

        # Aligned, opening, and continuing Shift JIS.
        if (d:=whole(20,x)) in active:
            assert c!=DOT
            edge(c,d,M)
        if b in leads:
            assert c!=DOT
            if valid(whole(20,x[:1])):
                edge(c,((I,a),),M)
            group(c,(20,a))

        # UTF-16BE at either offset. A pending low byte becomes the
        # high byte of the next scalar and needs an active completion.
        if (d:=chr(a*256+b)) in active:
            edge(c,d,M)
        if b in high25:
            group(c,(25,a))

        # UTF-8, with or without a partial scalar at the left edge.
        z = step(b'',x)
        if z and set(z[0])<=active and (not z[1] or z[1] in prefix26):
            edge(c,z[0],M)
        if chr(b) in AN or x[1:] in prefix26:
            group(c,(26,a))
            if m==13 and 0xe0<=b<0xf0:
                d = whole(26,x[1:]+WORD)
                if d in active:
                    group(c,(26,a),(d,),-DROP)
        group(c,(26,x),cap=0 if c==DOT else M)

    return edges,active|set(groups)|{(I,b) for b in range(0xa1,0xe0)}


def certificate():
    edges,nodes = build()
    # Each inequality is sum(f(tail))-f(src) <= cap. Find a feasible
    # table by monotone relaxation and directly verify every inequality.
    f = {c:-128 for c in nodes}
    uses = defaultdict(list)
    todo = deque()
    for c in AN+DOT:
        f[c] = 0
    for row in edges:
        src,tail,cap = row
        todo.append(row)
        for d in set(tail):
            uses[d].append(row)
    while todo:
        src,tail,cap = todo.popleft()
        value = sum(f[d] for d in tail)-cap
        if f[src]<value:
            assert value<=0
            f[src] = value
            todo.extend(uses[src])
    assert max(f.values())==0 and all(f[c]==0 for c in AN+DOT)
    for src,tail,cap in edges:
        assert sum(f[d] for d in tail)-f[src]<=cap
    print('Variables',len(nodes),'inequalities',len(edges),'max halfwidth value',max(f[I,b] for b in range(0xa1,0xe0)))
    print('Chain',[(c,f[c])for c in '⒘⊙⊥￥＄←∩℃→∪″▼'])


def margins(i,j):
    b = B[i]
    C = 12+HEADER[13][i]
    s = 13*(b-A)
    t = int(i==0)
    p = 13*(2*C-3*t)
    assert DROP*p==(2*C-t)*A-2*s and M*p==s-t*A
    out = {13:b*HEADER[13][j]-A*C+min(0,s-A*C)}
    for m,l in ((8,s-M*p),(1,3*(b-A)),(2,5*(b-A)),
                (4,min(8*(b-A)-HALF*p,16*(b-A)-M*p))):
        out[m] = b*HEADER[m][j]-A*(12+HEADER[m][i])+l
    assert 16*(b-A)>=M*p and min(out.values())>0
    assert min(out[1],out[2],out[13])>=out[8]
    return out


def examples():
    import exact_fill
    import lead_four
    import pulse_exit
    from five_versions import sample
    from optimize import solve
    from paired import declared, js_options
    for mod,n,j,prev,total in (
        (lead_four,14,2,23169,13869),
        (pulse_exit,34,1,21696,10174),
        (exact_fill,36,1,23134,10960),
    ):
        text,raw = sample(mod.CASE,n)
        assert solve(text,raw,2).bits==prev
        plan = declared(text,raw,j)
        assert plan.bits==total
        pos = last = declarations = 0
        rhs = A*prev
        m = margins(2,j)
        for e,mode,data in plan.segments:
            declarations+=int(e!=last)
            last = e
            rhs+=m[mode]
            while data:
                c = text[pos]
                words,modes = js_options(c)
                x = words[e or 3] if mode==4 else dict(modes)[mode]
                assert data.startswith(x) and (mode!=13 or c in HANZI or c==DOT)
                data = data[len(x):]
                pos+=1
        cost = 12*declarations+(rhs+B[2]-1)//B[2]
        assert pos==len(text) and cost<=total
        print(mod.__name__,prev,total,len(plan.segments),declarations,cost)


def verify():
    certificate()
    bytes_check()
    for i,j in product(range(3),repeat=2):
        m = margins(i,j)
        extra = 14*12*B[i]+3*m[13]+12*m[8]
        print('Widths',i,j,'ratio',Fraction(A,B[i]),'margins',m,'offset constant',extra)
    examples()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()

