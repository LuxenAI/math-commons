"""Forward witnesses for 287, 315 and 317 data bits."""
from pathlib import Path

from cuts import proofs
from emit import render, stream
from mappings import SHARED, units
from optimize import capacity, certify, solve
from projection import floor
from round_witness import cost, finish, pack


def match(prefix,labels,words,payload,d):
    text=prefix+payload.decode('cp1251')
    body=[]
    q=b''
    base=list(map(bytes.fromhex,words.split()))
    for (e,m),c,x in zip(labels,prefix,base,strict=True):
        y=SHARED[c] if e==30 else units(c)[e]
        body.append((e,m,y))
        assert (q+y).startswith(x) and cost(c,x)==0
        q=(q+y)[len(x):]
        assert q
    base.extend(finish(q,payload,d))
    expanded=pack(body+[(22,4,payload)])
    raw=b''.join(w for _,_,w in expanded)
    assert b''.join(base)==raw
    base=pack((min(e for e,w in units(c).items() if w==x),4,x)
              for c,x in zip(text,base,strict=True))
    return text,raw,expanded,base


def example(wide):
    tail=bytes.fromhex('a7c088a7d088a7a3c2a7')
    if wide:
        return match('”±ЁĄ§§ˇ§§·',[(29,4)]*3+[(6,4)]*6+[(30,13)],
                     'a1 b1 a1 c0 a7 a7 a1 a7 a7 b7',tail,4)
    return match('”±ĄĄˇЁ·',[(29,13)]*2+[(4,4)]*3+[(29,4),(30,13)],
                 'a1 b1 a1 c0 a1 a1 b7',tail,4)


def verify():
    folder=Path('out/fourth')
    folder.mkdir(exist_ok=True,parents=True)
    for wide,bits in [(False,[287,315,319]),(True,[289,315,317])]:
        text,raw,expanded,base=example(wide)
        print('Wide' if wide else 'Narrow',text,raw.hex())
        bounds=[p['bits'] for p in proofs(text,raw,True)]
        # The earlier packing bound is weaker on the second spelling.
        assert all(lo<=hi for lo,hi in zip(bounds,bits,strict=True))
        assert bounds==([287,307,311] if wide else [287,315,319])
        print('Packing bounds',bounds,flush=True)
        for band,v in enumerate((4,10,27)):
            assert len(stream(v,expanded))==bits[band]
            assert solve(text,raw,band,True).bits==floor(text,raw,band)==bits[band]
            if v>4:
                for kind,spelling in [('direct',expanded),('matched-base',base)]:
                    png=render(text,raw,'L',v,spelling)
                    (folder/f'{int(wide)}-v{v}-{kind}.png').write_bytes(png)
        print('Bits',bits,'reader checks at versions 10 and 27 passed',flush=True)
        for level in 'LMQH':
            stem=('wide-' if wide else '')+level
            for name,plan in [('matched-base',base),('direct',expanded)]:
                v=next(i for i in range(1,41) if len(stream(i,plan))<=capacity(i,level))
                (folder/f'{stem}-{name}.png').write_bytes(render(text,raw,level,v,plan))
            u,old,before=certify(text,raw,level,False)
            w,new,after=certify(text,raw,level,True)
            assert (old.bits,new.bits)==(456 if wide else 480,bits[0])
            if not wide:
                assert w==dict(L=3,M=3,Q=4,H=4)[level]
                assert capacity(w-1,level)<287<=capacity(w,level)
            (folder/f'{stem}-base.png').write_bytes(before)
            (folder/f'{stem}-expanded.png').write_bytes(after)
            print(level,'optimized base',u,old.bits,'expanded',w,new.bits,
                  'two readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
