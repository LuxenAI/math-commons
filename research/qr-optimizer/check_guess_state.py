"""Compare compressed guesses to guess.agrees and exhaustive segment costs."""
from random import Random
from itertools import product
from functools import cache
from text_qr import choices, route, payload
from optimize import HEADER, pack
from guess_state import START,extend,accepts
from guess import agrees,admissible
from emit import stream, render


def test_guesses():
    rng=Random(72436)
    keys=(0,32,64,126,127,128,129,159,160,161,191,192,215,223,224,239,240,247,248,252,253,255)
    n=0
    def words():
        yield b''
        for i in range(256):
            yield bytes([i])
            for j in range(256):
                yield bytes([i,j])
        for xs in product(keys,repeat=3):
            yield bytes(xs)
        tokens=[bytes([x]) for x in keys]+[bytes([i,j]) for i in (129,224,239) for j in (64,128,160,215,223,252)]
        tokens += [b'\xe0@'*i for i in (2,3,4)]+[b'x'*i for i in (5,9,10,19,20,21,36)]
        for _ in range(40000):
            yield b''.join(rng.choices(tokens,k=rng.randrange(1,30)))
        for _ in range(10000):
            yield rng.randbytes(rng.randrange(2,44))
    for raw in words():
        cut=rng.randint(0,len(raw))
        state=extend(extend(START,raw[:cut]),raw[cut:])
        for page in (-3,-20,-26):
            assert accepts(state,page)==agrees(raw,page),(raw,state,page)
        n+=1
    print('Guess streams',n,flush=True)



@cache
def follow(c,e,m):
    return next((x for page,mode,x in choices(c,e,0) if (page,mode)==(e,m)),None)


def reference(text,band,root):
    """Short inputs only. Keep every distinct aggregate byte string.

    Enumerate whole segments, including same-mode splits, allowing
    every possible assignment change at every boundary.
    """
    rows = [{} for _ in range(len(text)+1)]
    rows[0][root,b''] = 0
    for i,c in enumerate(text):
        for (page,history),cost in rows[i].items():
            for e,m,word in choices(c,page,None):
                if m==4 and abs(e)==26 and c=='\ufeff':
                    continue
                price = cost+HEADER[m][band]+12*(page!=e)
                phase = 0
                raw = b''
                for j in range(i,len(text)):
                    x = word if i==j else follow(text[j],e,m)
                    if x is None:
                        break
                    raw += x
                    value,phase = pack(m,phase,len(x))
                    price += value
                    group = history
                    if e<0 and m==4:
                        if not agrees(raw,min(e,-3)):
                            continue
                        if e in (-3,-20):
                            group += raw
                    key = e,group
                    dest = rows[j+1]
                    if price<dest.get(key,10**9):
                        dest[key] = price
    return min((price for (e,group),price in rows[-1].items()
                if e!=-2 and (e>0 or agrees(group,e))),default=None)


def test_routes():
    rng=Random(1847263)
    def generate():
        yield from map(''.join,product('01Aa§ÿｶ漢é',repeat=3))
        for x in ('ｶ','§','é','ß','ÿ','Ａ','漢','¥','¡','Þ','º','ＡＢＣ','â','ç','ｱ'):
            for k in (0,1,2,3,8,9,10):
                for prefix in ('','a'*k):
                    yield prefix+x+'a'*k
        for _ in range(2400):
            chars=rng.choice(['aA01A+-.éÁÿèà§¢¾ßÄÇø','ﾗｶｱAあ￥＄ａ漢机１a01A§￥¢','0Ⅱa1X⼆ｶﾍｷ･§ä北😀㐀\ufeff'])
            yield ''.join(rng.choices(chars,k=rng.randint(1,10)))
    n=0
    for i,text in enumerate(generate()):
        b=i%3
        for root in (-3,-20,-2,-26):
            a=reference(text,b,root)
            z=route(text,b,root,True)
            assert a==(z and z.bits),(text,root,b,a,z)
            if z:
                assert admissible(3 if root==-2 else root,z.segments)
                assert len(stream((1,10,27)[b],z.segments))==z.bits
            n+=1
    print('Route checks',n,flush=True)


def test_large():
    # Each A0 pair independently contributes A or 0 as Byte data.
    # Retaining all histories would give at least 2**1024 keys.
    pairs = 'A0'*1024
    cases = [
        (-3,pairs+'¡'),
        (-20,'a'*10+'ｶ'+pairs+'ｶ'),
        (-2,pairs+'¡'*20+'😀'),
        (-3,pairs+'À¡'+'a'*10),
    ]
    for root,text in cases:
        old = route(text,2,root)
        page = 3 if root==-2 else root
        assert old is not None and not admissible(page,old.segments)
        new = route(text,2,root,True)
        if new is not None:
            assert admissible(page,new.segments)
            assert len(stream(40,new.segments))==new.bits
            render(text,payload(new),'L',40,new.segments)
        print('Root',root,'scalars',len(text),'relaxed',old.bits,'refined',new and new.bits,flush=True)
        assert (new is None)==text.endswith('a'*10)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test_guesses()
    test_routes()
    test_large()
