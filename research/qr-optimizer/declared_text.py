"""Recheck the text examples with declared non-Latin-1 Byte encodings."""
from pathlib import Path

import emit
import reader_prior
import text_qr
from optimize import HEADER, band_of, capacity
from utf8_floor import LEVELS, area, byte_limit, kana

OUT = Path('out/declared-text')
TOP = dict(L=(38,20),M=(38,20),Q=(26,13),H=(39,20))


def lower(n,b):
    h = HEADER[4][b]
    return min(HEADER[1][b]+(10*n+2)//3,h+8*((n+1)//2),h+12+8*((n+2)//3))


def save(name,t,r,png):
    (OUT/(name+'.png')).write_bytes(png)
    (OUT/(name+'.txt')).write_text(t+'\n'+r.hex()+'\n')


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    for src,t,_,e in reader_prior.text_cases():
        qr = text_qr.first(t,e,declared=True)
        save(src.stem,t,qr.raw,qr.png)
        print(src.stem,e,qr.version,qr.plan.bits,'both readers passed',flush=True)
    for e in LEVELS:
        best = labelled = (0,0,0)
        for v in range(1,41):
            b = band_of(v)
            cap = capacity(v,e)
            n = 3*(byte_limit(v,e)-1)
            assert lower(n,b)==cap and lower(n+1,b)>cap
            k = next((k for k in range(1,41) if byte_limit(k,e)>=n),40)
            best = max(best,(area(k,v),k,v))
            k = next((k for k in range(1,41) if byte_limit(k,e)-1>=n),40)
            labelled = max(labelled,(area(k,v),k,v))
        gain,k,v = best
        assert (k,v)==TOP[e]
        assert labelled[1:]==((12,5) if e=='Q' else TOP[e])
        n = 3*(byte_limit(k-1,e)//3+1)
        text,raw = kana(n)
        old = text.encode()
        assert len(old)==n and byte_limit(k-1,e)<n<=byte_limit(k,e)
        assert all(lower(n,band_of(i))>capacity(i,e) for i in range(1,v))
        # Label even the UTF-8 baseline for readers that expect Latin-1.
        old_image = emit.render(text,old,e,k,[(26,4,old)])
        save(e+'-max-utf8',text,old,old_image)
        qr = text_qr.first(text,e,declared=True)
        assert qr.version==v and qr.raw==raw and qr.plan.bits==lower(n,band_of(v))
        save(e+'-max-short',text,raw,qr.png)
        print(e,k,'to',v,n,'UTF-8 bytes to',len(raw),f'{100*float(gain):.6f}%',
              'both readers passed',flush=True)

    # At Q alone the area record increases if both versions must declare.
    t = 'ｶ'*59
    assert byte_limit(11,'Q')==len(t.encode())==177
    assert lower(177,0)==capacity(5,'Q')
    qr = text_qr.first(t,'Q',declared=True)
    assert qr.version==5 and qr.raw==b'\xb6'*59
    png = emit.render(t,t.encode(),'Q',12,[(26,4,t.encode())])
    save('Q-both-utf8',t,t.encode(),png)
    save('Q-both-short',t,qr.raw,qr.png)
    print('Q with both encodings declared, 12 to 5, both readers passed')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
