"""A global cost bound for arbitrary leads. See COUNT_FLOOR.md."""
from collections import Counter
from fractions import Fraction
from itertools import product

from joint_floor import whole
from mappings import HANZI, PLAIN, SHARED, clean, units
from optimize import HEADER, offers
from projection import SET


DOT = '·'
WORD = bytes.fromhex('a1a4')
M = 11
A = 299
B = (905,959,1003)


def heights():
    assert SHARED.keys()-HANZI.keys()=={DOT} and SHARED[DOT]==WORD
    for c,x in PLAIN.items():
        assert any(e>0 for e,m in offers(c,True)[x])==(c in HANZI or c==DOT)
    links = []
    for c,x in HANZI.items():
        assert (29,4) in offers(c,True)[x]
        d = whole(30,x)
        if d!='\ufffd':
            assert len(d)==1 and not d.isascii()
            links.append((c,d,int(c not in SHARED)))
    h = Counter({DOT:M,'疯':2,'锋':2})
    for _ in range(M+1):
        for c,d,z in links:
            h[c] = max(h[c],h[d]+z)
    assert max(h.values())==M
    assert all(h[c]>=h[d]+z for c,d,z in links)
    assert whole(30,WORD)==DOT
    print('EUC-KR ordinary edges',len(links),'height span',M)
    return lambda c:0 if c.isascii() else h[c]-M


def direct(f):
    # Stateless complete native cells on single-byte and East Asian pages.
    for e in sorted(SET-{20,25,26,30}):
        def delta(c,x):
            d = whole(e,x)
            return sum(map(f,d))-f(c) if '\ufffd' not in d else -100
        top = max(delta(c,x) for c,x in HANZI.items())
        dot = delta(DOT,WORD)
        assert top<=M and dot<=0 and dot+top<=-1
        print('Assignment',e,'ordinary max',top,'dot',dot)
    # The high lead of a native word cannot complete alone on these pages.
    for e in (28,29,30):
        assert all(whole(e,bytes([b]))=='\ufffd' for b in range(0x81,256))


def shift_jis(f):
    # Only completions on a halfwidth byte are needed here.
    high = max(f(d) for a,b in product(range(128,256),range(0xa1,0xe0))
               if len(d:=whole(20,bytes([a,b])))==1 and d!='\ufffd')
    assert high<=-2
    assert whole(20,WORD)=='｡､'
    assert f('｡')==f('､')==-M
    # When shifted, the first byte closes a two-byte scalar and A4
    # produces an additional halfwidth scalar.
    assert max(-2*M,high-M)+M<=-1
    assert all(f(chr(k))==-M for k in range(0xff61,0xffa0))
    print('Shift JIS halfwidth completion max',high)


def utf16(f):
    assert whole(25,WORD)=='ꆤ'
    aligned = max(f(chr(a*256+b))-f(c) for c,(a,b) in HANZI.items())
    assert f('ꆤ')<=0 and f('ꆤ')+aligned<=-1
    dot = max(f(chr(p*256+0xa1)) for p in range(256))
    after = max(f(chr(0xa400+a))-f(c) for c,(a,b) in HANZI.items())
    assert dot<=0 and dot+after<=-1
    print('Shifted UTF-16BE dot',dot,'following max',after)


def utf8(f):
    # A native dot finishes a three-byte scalar. The previous H,
    # if present, closes its own scalar on its FIRST byte.
    stop = {}
    for i in range(128,65536):
        c = chr(i)
        if clean(c):
            last = c.encode()[-1]
            stop[last] = max(stop.get(last,-M),f(c))
    possible = []
    for c,(a,b) in HANZI.items():
        if a not in stop or not 0xe0<=b<0xf0:
            continue
        d = whole(26,bytes([b])+WORD)
        if len(d)==1 and d!='\ufffd':
            possible.append(stop[a]-f(c)+f(d))
    assert max(possible)<=-1
    print('UTF-8 pairs',len(possible),'maximum charge',max(possible))


def bytes_check():
    labels = 0
    for i in range(65536):
        c = chr(i)
        if not clean(c) or c=='\ufffd':
            continue
        for e,x in units(c).items():
            if e==26:
                assert x==c.encode()
                continue
            assert whole(e,x)==c
            if e==20 and len(x)==1 and not c.isascii():
                assert 0xff61<=ord(c)<=0xff9f
            labels+=1
    print('Direct non-UTF8 Byte labels',labels)


def charges(i,j):
    # All weights are scaled by B[i]. The character potential cancels
    # exactly since both readers return the same whole string.
    b = B[i]
    assert b>A
    C = HEADER[13][i]+12
    s = 13*(b-A)
    t = int(i==0)
    p = (2*C-t)*A-2*s
    assert p>0 and s-t*A==M*p
    # A missing narrow singleton discount at a matched pair is
    # paid for by an unmatched assignment-29 cell. A spare 30 cell
    # is available whenever an extra switch must be paid.
    margins = {13:b*HEADER[13][j]-A*C+min(0,s-A*C)}
    for m,l in ((8,s-M*p),(1,3*(b-A)),(2,5*(b-A)),
                (4,min(8*(b-A)-9*p,16*(b-A)-M*p))):
        margins[m] = b*HEADER[m][j]-A*(HEADER[m][i]+12)+l
    assert 16*(b-A)>=M*p and min(margins.values())>0
    return p,margins


def examples():
    import exact_fill
    import lead_four
    import pulse_exit
    from five_versions import sample
    from optimize import solve
    from paired import declared, js_options
    for mod,n,j,prev,total,bound in (
        (lead_four,14,2,23169,13869,10847),
        (pulse_exit,34,1,21696,10174,8880),
        (exact_fill,36,1,23134,10960,9429),
    ):
        text,raw = sample(mod.CASE,n)
        assert solve(text,raw,2).bits==prev
        plan = declared(text,raw,j)
        assert plan.bits==total
        pos = last = declarations = 0
        rhs = A*prev
        _,margins = charges(2,j)
        for e,m,data in plan.segments:
            declarations+=int(e!=last)
            last = e
            rhs+=margins[m]
            while data:
                c = text[pos]
                words,modes = js_options(c)
                x = words[e or 3] if m==4 else dict(modes)[m]
                assert data.startswith(x) and (m!=13 or c in HANZI or c==DOT)
                data = data[len(x):]
                pos+=1
        assert pos==len(text) and 12*declarations+(rhs+B[2]-1)//B[2]==bound
        print(mod.__name__,prev,total,len(plan.segments),declarations,bound)


def verify():
    f = heights()
    direct(f)
    shift_jis(f)
    utf16(f)
    utf8(f)
    bytes_check()
    for i,j in product(range(3),repeat=2):
        p,margins = charges(i,j)
        print('Widths',i,j,'ratio',Fraction(A,B[i]),'height scale',p,
              'segment margins',margins,'minimum',Fraction(min(margins.values()),B[i]))

    examples()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
