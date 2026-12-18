"""Verify the 361-bit equality example on two readers at every level."""
from pathlib import Path

from cuts import proofs
from direct_witness import example
from emit import render, stream
from optimize import capacity, certify, solve
from projection import floor


def verify():
    folder=Path('out/third')
    folder.mkdir(exist_ok=True,parents=True)
    text,raw,segments,base=example(3)
    print('Scalars',len(text),'bytes',len(raw),'payload',raw.hex())
    for band,(version,bits) in enumerate(((3,361),(10,381),(27,385))):
        assert len(stream(version,segments))==bits
        assert solve(text,raw,band,True).bits==floor(text,raw,band)==bits
    assert [p['bits'] for p in proofs(text,raw,True)][:2]==[361,381]
    assert [solve(text,raw,band,False).bits for band in range(3)]==[776,934,938]
    for level,v in zip('LMQH',(3,4,4,5),strict=True):
        assert capacity(v-1,level)<361<=capacity(v,level)
        for name,plan in [('matched-base',base),('direct',segments)]:
            w=next(i for i in range(1,41) if len(stream(i,plan))<=capacity(i,level))
            (folder/f'{level}-{name}.png').write_bytes(render(text,raw,level,w,plan))
        u,old,before=certify(text,raw,level,False)
        w,new,after=certify(text,raw,level,True)
        assert (w,new.bits)==(v,361)
        (folder/f'{level}-base.png').write_bytes(before)
        (folder/f'{level}-expanded.png').write_bytes(after)
        print(level,'previous capacity',capacity(v-1,level),'optimized base',u,old.bits,
              'expanded',w,new.bits,'two readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
