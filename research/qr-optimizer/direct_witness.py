"""Emit the 881-bit example and verify fixed-input prices independently."""
from pathlib import Path

from cuts import proofs
from emit import render, stream
from mappings import HANZI, SHARED, units
from optimize import capacity, certify, solve
from projection import floor
from round_witness import PAYLOAD, cost, finish, pack


def example(d=2):
    prefix='”±ˇĄ·‘”'
    tail=PAYLOAD[:2]+bytes([0xae])+PAYLOAD[3:]
    assert d in (2,3)
    if d==3:
        tail=bytes.fromhex('a4a1a1a7a4a1a1c3a1a1d3a1a1e3a1b0a1c0b1c1d19f')
    text=prefix+tail.decode('cp1251')
    segments=[(29,13,HANZI['”']+HANZI['±']),
              (4,4,units('ˇ')[4]+units('Ą')[4]),
              (30,13,b''.join(SHARED[c] for c in '·‘”')),
              (22,4,tail)]
    raw=b''.join(w for _,_,w in segments)
    words=list(map(bytes.fromhex,'a1 b1 a1 c0 b7 a1 a1'.split()))
    q=b''
    for e,c,x in zip((29,29,4,4,30,30,30),prefix,words,strict=True):
        y=SHARED[c] if e==30 else units(c)[e]
        assert (q+y).startswith(x) and cost(c,x)==0
        q=(q+y)[len(x):]
        assert q
    assert q==bytes.fromhex('a4a1aea1b1')
    words.extend(finish(q,tail,d))
    assert b''.join(words)==raw
    assert (len(text),len(raw))==((94,99) if d==2 else (29,34))
    base=pack((min(e for e,w in units(c).items() if w==x),4,x)
              for c,x in zip(text,words,strict=True))
    return text,raw,segments,base


def verify():
    folder=Path('out/direct')
    folder.mkdir(exist_ok=True,parents=True)
    text,raw,segments,base=example()
    for band,(version,bits) in enumerate(((6,881),(10,901),(27,905))):
        assert len(stream(version,segments))==bits
        assert solve(text,raw,band,True).bits==floor(text,raw,band)==bits
    assert [p['bits'] for p in proofs(text,raw,True)][:2]==[881,901]
    assert [solve(text,raw,band,False).bits for band in (0,1)]==[1944,2313]
    print('Scalars',len(text),'bytes',len(raw),'payload',raw.hex())
    print('Optimal expanded prices 881, 901, 905')
    for level,v,bits in [('L',6,881),('M',7,881),('Q',9,881),('H',10,901)]:
        assert capacity(v-1,level)<881<=bits<=capacity(v,level)
        explicit=render(text,raw,level,v,segments)
        (folder/f'{level}-direct.png').write_bytes(explicit)
        u=next(i for i in range(1,41) if len(stream(i,base))<=capacity(i,level))
        (folder/f'{level}-matched-base.png').write_bytes(render(text,raw,level,u,base))
        w,old,before=certify(text,raw,level,False)
        r,new,after=certify(text,raw,level,True)
        assert (r,new.bits)==(v,bits)
        (folder/f'{level}-base.png').write_bytes(before)
        (folder/f'{level}-expanded.png').write_bytes(after)
        print(level,'previous capacity',capacity(v-1,level),
              'matched base',u,len(stream(u,base)),'optimized base',w,old.bits,
              'expanded',r,new.bits,'two readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
