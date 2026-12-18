"""Sharp lower envelopes by UTF-8 length when payload bytes may change."""
from csv import writer
from fractions import Fraction
from pathlib import Path

import emit
from guess import agrees
from mappings import units
from optimize import HEADER, band_of, capacity

OUT = Path('out/utf8-floor')
LEVELS = 'LMQH'
MAXIMAL = dict(L=(26,13),M=(12,5),Q=(12,5),H=(39,20))


def byte_limit(v,level):
    return (capacity(v,level)-HEADER[4][band_of(v)])//8


def floor_bits(n,band):
    """Minimum unpadded cost across all texts of n UTF-8 bytes, ignoring overflow."""
    if n<1 or band not in range(3):
        raise ValueError('Expected a positive UTF-8 length and a band from 0 to 2')
    q,r = divmod(n,3)
    return min(HEADER[1][band]+(10*n+2)//3,
               HEADER[4][band]+8*min((n+1)//2,q+r))


def first_possible(n,level):
    """Return None at an unreachable length. The floor is not monotone."""
    return next((v for v in range(1,41)
                 if floor_bits(n,band_of(v))<=capacity(v,level)),None)


def kana(n):
    q,r = divmod(n,3)
    return 'ｶ'*q+'a'*r,b'\xb6'*q+b'a'*r


def alphabet():
    # Check all reversible one-byte Shift JIS words in this grammar.
    singles = [bytes([i]) for i in range(256)]
    counts = set()
    for x in singles:
        try:
            c = x.decode('shift_jis')
        except UnicodeError:
            continue
        if units(c).get(20)==x:
            counts.add(len(c.encode()))
    assert counts=={1,3} and units('ｶ')[20]==b'\xb6'
    assert units('ÿ')[3]==b'\xff'
    assert all(agrees(b'\xb6'*n+b'a'*r,-20) and agrees(b'\xff'*n+b'a'*(r%2),-3)
               for n in (1,2,3,10,1000) for r in range(3))
    for b in range(3):
        # Numeric beats a sole Alphanumeric or native segment at the same U.
        assert HEADER[1][b]==HEADER[2][b]+1
        assert HEADER[8][b]+13>=HEADER[1][b]+10
        assert min(h[b] for h in HEADER.values())>=12
        for r in range(3):
            assert 8*r*3<=8*r+12*3
    print('Possible UTF-8 sizes of a one-byte Shift JIS scalar',sorted(counts))


def area(k,v):
    return 1-Fraction(17+4*v,17+4*k)**2


def verify():
    alphabet()
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'capacity.csv').open('w',newline='') as fh:
        w = writer(fh)
        w.writerow(('level','version','capacity_bits','max_utf8_length',
                    'missing_length','max_old_version','area_bound_percent'))
        for e in LEVELS:
            top = (Fraction(-1),0,0)
            for v in range(1,41):
                b = band_of(v)
                cap = capacity(v,e)
                n = 3*byte_limit(v,e)
                assert n>=21 and cap%8==0
                assert floor_bits(n,b)==cap-4 and floor_bits(n-1,b)>cap
                # Every other length below n fits by the Kana + ASCII formula.
                assert max(floor_bits(u,b) for u in range(1,n-1))<=cap
                assert first_possible(n,e)==first_possible(n-2,e)==v
                assert first_possible(n-1,e)==(v+1 if v<40 else None)
                assert all(floor_bits(n+i,b)>cap for i in (1,2,3))
                # A UTF-8 Byte spelling is always available for the old
                # input when the bytes fit. Otherwise use the absolute cap.
                k = next((i for i in range(1,41) if byte_limit(i,e)>=n),40)
                top = max(top,(area(k,v),k,v))
                w.writerow((e,v,cap,n,n-1,k,f'{100*float(area(k,v)):.6f}'))
            ratio,k,v = top
            assert (k,v)==MAXIMAL[e]
            print(e,k,'to',v,'max area fraction',ratio,f'{100*float(ratio):.6f}%')
    print('Verified all 160 length gaps')


def render(name,text,raw,level,v):
    segments = [(0,4,raw)]
    bits = len(emit.stream(v,segments))
    png = emit.render(text,raw,level,v,segments)
    (OUT/(name+'.png')).write_bytes(png)
    (OUT/(name+'.txt')).write_text(text+'\n'+raw.hex()+'\n')
    return bits


def witnesses():
    OUT.mkdir(parents=True,exist_ok=True)
    for e,(k,v) in MAXIMAL.items():
        n = 3*byte_limit(v,e)
        text,raw = kana(n)
        assert len(text.encode())==n and set(units('ｶ'))=={20,26}
        assert byte_limit(k-1,e)<n<=byte_limit(k,e)
        x = render(e+'-utf8',text,text.encode(),e,k)
        y = render(e+'-short',text,raw,e,v)
        assert y==floor_bits(n,band_of(v))==capacity(v,e)-4
        print(e,len(text),'scalars',n,'UTF-8 bytes',k,x,'to',v,y,
              'both readers passed',flush=True)


def boundaries():
    """Both sides of the missing length, plus the next-version spelling."""
    total = 0
    for e in LEVELS:
        for v in range(1,41):
            n = 3*byte_limit(v,e)
            for u in (n-2,n-1,n):
                k = first_possible(u,e)
                if k is None:
                    assert v==40 and u==n-1
                    continue
                t,r = kana(u)
                assert len(t.encode())==u and agrees(r,-20)
                s = [(0,4,r)]
                assert len(emit.stream(k,s))==floor_bits(u,band_of(k))
                png = emit.render(t,r,e,k,s)
                total += 1
                if v==1 and e=='H':
                    (OUT/f'hole-{u}.png').write_bytes(png)
                    (OUT/f'hole-{u}.txt').write_text(t+'\n'+r.hex()+'\n')
            print(e,v,n-2,n-1,n,'passed',total,flush=True)
    assert total==476
    print('Both readers passed',total,'images. Four missing lengths beyond version 40.')


if __name__=='__main__':
    from sys import argv
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    witnesses()
    if argv[1:]==['--boundaries']:
        boundaries()
