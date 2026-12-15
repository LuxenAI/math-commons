"""A two-sided text potential for arbitrary leads. See FLANK_FLOOR.md."""
from collections import defaultdict, deque
from fractions import Fraction
from itertools import product

from block_floor import catalogue, sjis_leads, step, valid, whole
from count_floor import DOT, WORD, bytes_check
from mappings import HANZI, SHARED, units
from optimize import AN, HEADER
from projection import SET


M = 45
DROP = 20
ECI = 33
END = 17
A = 13*(2*M+DROP)
B = (A+DROP+55*M,A+60*M,A+64*M)
# Distinguish the inactive halfwidth singletons on assignment 20.
I = ('half',)


# Only these two scalars need an output upper bound above f.
HI = '⒘⊙'
MAY_DOT = 'next C++ dot possible'


def U(c):
    return ('upper',c) if c in HI else c


def F(c):
    return 'flanked',c


def build():
    words = [(c,m,x) for c,m,x in catalogue() if m==8 or c==DOT or c in HANZI]
    assert len(words)==6872+7104+1
    active = {c for c,m,x in words}|set(AN)
    direct = SET-{20,25,26}
    assert {e:whole(e,WORD) for e in direct if set(whole(e,WORD))<=active}=={
        15:'”¤',21:'ˇ¤',29:'・',30:DOT}
    dots = units(DOT)
    assert not set(dots)&{20,25,29,30}
    assert dots[28]==bytes.fromhex('a150') and dots[26]==DOT.encode()
    assert all(len(x)==1 for e,x in dots.items() if e not in {26,28})
    assert all(m==13 for c,m,x in words if c==DOT)
    groups = defaultdict(set)
    edges = set()

    def edge(src,tail,cap,maximum=True):
        edges.add((src,tuple(U(d) if maximum and isinstance(d,str) else d for d in tail),cap))
    # These scalars have no one-byte spelling. A Byte copy can
    # always cover M even if only its C++ output is flanked.
    for c in HI:
        assert all(len(x)>=2 for x in units(c).values())
        assert ord(c)%256 not in map(ord,AN)
        edge(U(c),[c],0,False)
        edge(U(c),[F(c)],0)
        edge(c,[U(c)],M)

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
        groups[MAY_DOT,b[-1]].add(c)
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
            # When the second native byte necessarily starts a
            # non-dot after this completion, its first scalar cannot
            # be flanked. Other groups retain the maximum.
            plain = key[0]==25 or (key[0]==26 and isinstance(key[1],int))
            edge(key,d,0,not plain)
    for b in range(0xa1,0xe0):
        group((I,b),(20,b),cap=0)

    # Except on HI, F(c) <= f(c). For Byte copies allow a debt
    # only out of body slack or the declaration that breaks a flank.
    for c in active:
        if c not in HI:
            edge(c,[F(c)],0)
        if c in AN or c==DOT:
            edge(F(c),[c],0)
            continue
        for e,z in units(c).items():
            if len(z)==1:
                edge(F(c),[c],0)
            elif e==26:
                edge(F(c),[c],8*len(z)*M//13)
            else:
                assert e in {28,29,20} and len(z)==2
                edge(F(c),[c],16*M//13+ECI)
                if e==29:
                    edge(F(c),[c,whole(e,WORD)],M)
    for c,m,x in words:
        a,b = x
        assert b!=0 and (whole(30,x)==DOT)==(c==DOT)
        # Ordinary direct substitutions and splitting single-byte pages.
        for e in direct:
            y = whole(e,x)
            if not set(y)<=active:
                continue
            if e==30 and m==13:
                assert len(y)==1
                if c in SHARED:
                    assert y==c
                edge(c,y,0,False)
                if y in HI:
                    assert c=='⒘' and y=='⊙'
                    edge(c,y,ECI)
                edge(F(c),[F(y)],0 if c in SHARED else -DROP)
            else:
                edge(c,y,0 if c==DOT else M)
            if c!=DOT:
                if e==30 and m==13:
                    edge(F(c),y,ECI+END)
                elif e==30 and m==8:
                    edge(F(c),y,M+ECI)
                    assert len(y)==1
                    edge(F(c),[F(y)],M)
                elif e in {15,21,29}:
                    edge(F(c),y,M+(4*M//13 if e in dots else ECI))
                    if m==8:
                        edge(F(c),y+whole(e,WORD),M)
                else:
                    extra = 8*len(dots[e])*M//13 if e in dots else 2*ECI
                    edge(F(c),y,M+extra)
            if e!=30 and m==13 and c!=DOT:
                dot = whole(e,WORD)
                if set(dot)<=active:
                    edge(F(c),y+dot,-DROP)
                    if c in HI:
                        edge(c,y+dot,-DROP)

        # Aligned, opening, and continuing Shift JIS.
        if (d:=whole(20,x)) in active:
            assert c!=DOT
            edge(c,d,M)
            edge(F(c),d,M+2*ECI)
        if b in leads:
            assert c!=DOT
            if valid(whole(20,x[:1])):
                edge(c,((I,a),),M)
            group(c,(20,a))

        # UTF-16BE at either offset. A pending low byte becomes the
        # high byte of the next scalar and needs an active completion.
        if (d:=chr(a*256+b)) in active:
            edge(c,d,M)
            edge(F(c),d,M+2*ECI)
        if b in high25:
            group(c,(25,a))

        # UTF-8, with or without a partial scalar at the left edge.
        z = step(b'',x)
        if z and set(z[0])<=active and (not z[1] or z[1] in prefix26):
            edge(c,z[0],M)
            # A following native dot would need one pending byte.
            assert len(z[1])!=1
            if not z[1]:
                edge(F(c),z[0],M+8*M//13)
        if chr(b) in AN or x[1:] in prefix26:
            group(c,(MAY_DOT if b==0xc2 else 26,a))
            if m==13 and 0xe0<=b<0xf0:
                d = whole(26,x[1:]+WORD)
                if d in active:
                    group(c,(26,a),(d,),-DROP)
        group(c,(26,x),cap=0 if c==DOT else M)

    return edges,set(map(U,HI))|active|set(map(F,active))|set(groups)|{(I,b) for b in range(0xa1,0xe0)}


def certificate():
    edges,nodes = build()
    # Each inequality is sum(f(tail))-f(src) <= cap. Find a feasible
    # table by monotone relaxation and directly verify every inequality.
    f = {c:-1024 for c in nodes}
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
            assert value<=100
            f[src] = value
            todo.extend(uses[src])
    assert len(nodes)==25417 and len(edges)==191240
    assert max(v for c,v in f.items() if isinstance(c,str))==0
    assert all(f[c]==f[F(c)]==0 for c in AN+DOT)
    assert all(f[I,b]<=0 for b in range(0xa1,0xe0))
    assert [f[F(c)] for c in HI]==[40,20]
    for src,tail,cap in edges:
        assert sum(f[d] for d in tail)-f[src]<=cap
    assert f['±']<=-60 and min(f[c] for c in '豈姣')>=-M
    print('Variables',len(nodes),'inequalities',len(edges))
    print('Chain',[(c,f[c],f[F(c)])for c in '⒘⊙⊥￥＄←∩℃→∪″▼±豈姣'])
    return f


def prices(i,j):
    b = B[i]
    C = 12+HEADER[13][i]
    s = 13*(b-A)
    t = int(i==0)
    p = 13*(2*C-3*t)
    assert DROP*p==(2*C-t)*A-2*s and M*p==s-t*A
    assert ECI*13>=8*M and 13*(b-A)>=M*p
    # Interior nonsingleton 29 runs, then 0, 1 or 2 terminal runs on 30.
    assert 3*s>=2*C*A
    for r in range(3):
        assert s+r*(s-END*p+t*A-C*A)>=min(0,s-A*C)
    m = {13:b*HEADER[13][j]-A*C+min(0,s-A*C)}
    for mode,l in ((8,s-M*p),(1,3*(b-A)),(2,5*(b-A)),(4,0)):
        m[mode] = b*HEADER[mode][j]-A*(12+HEADER[mode][i])+l
    fee = 12*b-ECI*p
    assert min(m.values())>0 and fee>0
    return fee,m


def endpoints():
    from queue_floor import canon, starts, transitions
    # Neither a dot nor the exceptional input ⒘ in the first three blocks.
    queues = {'±'}
    for n in (2,3):
        seen = set()
        todo = []

        def add(q,p,e):
            assert q and DOT not in q and '⒘' not in q
            state = q,p,e
            if state not in seen:
                seen.add(state)
                todo.append(state)

        for q in queues:
            for i,c in enumerate(q):
                for e,d,p in starts(c):
                    add(q[i+1:]+q[:i]+d,p,e)
        while todo:
            q,p,e = todo.pop()
            if not p:
                queues.add(canon(q))
            for d,t in transitions(q[0],e,p):
                add(q[1:]+d,t,e)
        print('First blocks',n,'queues',len(queues),'internal states',len(seen))

    # Three remaining blocks. Two other possible queues are 蠕宠 and
    # 寰宠, whose first two JS scalars are already known up to rotation.
    assert set('豈姣粂崖漯蓿考蕉邯驼蠕寰宠').isdisjoint(HI)
    for c in '豈姣粂崖漯蓿考蕉邯驼':
        for e in SET:
            for d,p in transitions(c,e,b''):
                if d:
                    assert not d.startswith(DOT)
                else:
                    assert e==26 and len(p)==2
    assert not any(m==13 and whole(26,x)==c for c,m,x in catalogue())
    print('First four and last three declarations have no flank cost')


def bonus(i):
    C = 12+HEADER[13][i]
    p = 13*(2*C-3*int(i==0))
    s = 13*(B[i]-A)
    assert s<=A*C
    return (7*ECI+60)*p+2*A*C+s


def offset(i,j):
    fee,m = prices(i,j)
    k = min(m.values())
    # OPENING_FLOOR.md and QUEUE_FLOOR.md. Use a linear combination
    # of the segment count and the actual data header bit count.
    h = min(HEADER[mode][j] for mode in m)
    slope = min([k//h]+[(v-k)//(HEADER[mode][j]-h) for mode,v in m.items()
                         if HEADER[mode][j]>h])
    assert all(v>=k+slope*(HEADER[mode][j]-h) for mode,v in m.items())
    rows = []
    for e in range(14,75):
        n = max(e+1,28,51-e,74-2*e)
        headers = (680,754,804)[j]-12*e
        extra = max(3*(m[13]-k),slope*(headers-h*n))
        rows.append(fee*e+k*n+extra)
    return min(rows)+bonus(i)


def areas():
    from optimize import capacity
    for ecc in 'LMQH':
        cases = []
        for a in range(2,41):
            i = int(a>10)+int(a>27)
            for b in range(1,a):
                j = int(b>9)+int(b>26)
                left = B[i]*capacity(b,ecc)
                right = A*(1+capacity(a-1,ecc))+offset(i,j)
                if left>=right:
                    cases.append((Fraction((4*b+17)**2,(4*a+17)**2),a,b))
        area,a,b = min(cases)
        print('Area',ecc,a,b,'retained at least',area,'saving bound rounded',f'{float(1-area):.6%}')


def crossing_cost(text,words,f):
    # Double units permit a reserve split equally between two flanks.
    paid = 0
    for i in range(1,len(text)):
        if words[i-1][0]==words[i][0]:
            continue
        if DOT not in text[i-1:i+1]:
            if any(words[k][:2]==(30,13) and text[k]=='⒘' for k in (i-1,i)):
                paid+=2*ECI
            continue
        for k in (i-1,i):
            if not (0<k<len(text)-1 and text[k]!=DOT and text[k-1]==text[k+1]==DOT):
                continue
            e,m,x = words[k]
            # With no prefix on either side, residual charges
            # already within the ordinary word allowance need no ECI.
            if e in (20,30) and m in (8,13):
                limit = END if (e,m)==(30,13) else M
                y = whole(e,x)
                excess = max(0,sum(f[U(d)] for d in y)-f[F(text[k])]-limit)
                if excess:
                    paid+=2*ECI
            elif e==28 and m in (8,13):
                y = whole(e,x)
                excess = max(0,sum(f[U(d)] for d in y)-f[F(text[k])]-M)
                assert excess<=16*M//13
                paid+=excess
            else:
                paid+=2*ECI
    return paid


def examples(f):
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
        pos = last = declarations = plain = 0
        path = []
        rhs = A*prev
        fee,m = prices(2,j)
        for e,mode,data in plan.segments:
            declarations+=int(e!=last)
            last = e
            rhs+=m[mode]
            start = pos
            while data:
                c = text[pos]
                words,modes = js_options(c)
                x = words[e or 3] if mode==4 else dict(modes)[mode]
                assert data.startswith(x) and (mode!=13 or c in HANZI or c==DOT)
                path.append((e,mode,x))
                data = data[len(x):]
                pos+=1
            plain+=int(mode==13 and DOT not in text[start:pos])
        assert any(whole(e or 3,x)!=c for c,(e,mode,x) in zip(text,path))
        assert plain>=2 and declarations>=14
        p = 13*2*(12+HEADER[13][2])
        paid = min(crossing_cost(text,path,f),2*ECI*(declarations-7))
        extra = (plain-2)*(A*(12+HEADER[13][2])-13*(B[2]-A))
        extra+=p*(2*ECI*(declarations-7)-paid)//2
        cost = (fee*declarations+rhs+bonus(2)+extra+B[2]-1)//B[2]
        assert pos==len(text) and cost<=total
        print(mod.__name__,prev,total,len(plan.segments),declarations,plain,paid,cost)


def verify():
    f = certificate()
    bytes_check()
    endpoints()
    for i,j in product(range(3),repeat=2):
        fee,m = prices(i,j)
        extra = offset(i,j)
        print('Widths',i,j,'ratio',Fraction(A,B[i]),'fee',fee,'margins',m,'offset constant',extra)
    assert (A,B)==(1430,(3925,4130,4310))
    assert offset(2,1)==1566344
    middle = (A*21696+offset(2,1)+B[2]-1)//B[2]
    assert middle==7562
    print('Minimum middle price at wide X = 21696',middle)
    areas()
    examples(f)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()

