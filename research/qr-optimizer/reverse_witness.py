"""Attainment of the one-assignment reverse minimum in each band."""
from pathlib import Path

from cuts import proofs
from emit import render, stream
from mappings import CODECS, SHARED, units
from optimize import capacity, certify, solve
from projection import floor
from round_witness import pack


def example():
    labels=[(0,4,'c3'),(22,4,'83f3e3a7d4a7d0a4a7c0a4a7a7'),
            (30,13,'a1a4'),(29,4,'a1eca7b7a7d5'),(26,4,'e4baa5')]
    expanded=[(e,m,bytes.fromhex(h)) for e,m,h in labels]
    text='Ãѓуг§Ф§Р¤§А¤§§·§Хд亥'
    words=list(map(bytes.fromhex,
        'c383 f3 e3 a7d4 a7 d0a4 a7 c0 a4 a7 a7a1 a4 a1ec a7 b7 a7 d5 e4 baa5'.split()))
    raw=b''.join(w for _,_,w in expanded)
    assert b''.join(words)==raw
    base=pack((min(e for e,w in units(c).items() if w==x),4,x)
              for c,x in zip(text,words,strict=True))
    lead=b''
    i=0
    for e,m,data in expanded:
        segment=data.decode(CODECS[e or 3] if m==4 else 'euc_kr')
        for c in segment:
            assert text[i]==c
            y=SHARED[c] if m==13 else units(c)[e or 3]
            assert (lead+words[i]).startswith(y)
            lead=(lead+words[i])[len(y):]
            i+=1
            assert bool(lead)==(i<len(text))
        if e==22:
            assert lead[::-1].hex()=='a7eca1a4a1'
    assert i==len(text)
    return text,raw,expanded,base


def verify():
    folder=Path('out/reverse')
    folder.mkdir(exist_ok=True,parents=True)
    text,raw,expanded,base=example()
    print(text,raw.hex(),len(text),'scalars',len(raw),'bytes')
    bounds=[p['bits'] for p in proofs(text,raw,True)]
    assert bounds==[309,338,342]
    print('Packing',bounds)
    for b,(v,bits) in enumerate(((5,309),(10,343),(27,345))):
        assert solve(text,raw,b,True).bits==len(stream(v,expanded))==floor(text,raw,b)==bits
        for kind,plan in [('matched-base',base),('direct',expanded)]:
            (folder/f'v{v}-{kind}.png').write_bytes(render(text,raw,'L',v,plan))
        print('Width example at',v,'cost',bits,'two readers passed',flush=True)
    for level in 'LMQH':
        for kind,flag,bits in [('base',False,512),('expanded',True,309)]:
            v,plan,png=certify(text,raw,level,flag)
            assert plan.bits==bits and capacity(v-1,level)<bits<=capacity(v,level)
            (folder/f'{level}-{kind}.png').write_bytes(png)
            print(level,kind,v,bits,'two readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
