"""Match the three sharp direct-exit prices, including the nine-word case."""
from pathlib import Path

from cuts import proofs
from emit import render, stream
from fourth_witness import example, match
from optimize import capacity, certify, solve
from projection import floor


def nine():
    return match('”šХ¨·”',[(28,4),(26,4),(29,4)]+[(30,13)]*3,
                 'a1 a8 c5 a1a7 b7 a1',bytes.fromhex('c088a7d088a7a3c2a7'),5)


def verify():
    folder=Path('out/shortest')
    folder.mkdir(exist_ok=True,parents=True)
    cases=(nine(),example(False),example(True))
    prices=([283,317,319],[287,315,319],[289,315,317])
    for i,((text,raw,direct,base),row) in enumerate(zip(cases,prices,strict=True)):
        print(text,raw.hex(),'packing',[p['bits'] for p in proofs(text,raw,True)])
        for j,v in enumerate((4,10,27)):
            assert len(stream(v,direct))==row[j]==floor(text,raw,j)==solve(text,raw,j,True).bits
            if i==j:
                for kind,plan in [('matched-base',base),('direct',direct)]:
                    (folder/f'v{v}-{kind}.png').write_bytes(render(text,raw,'L',v,plan))
                print('Attained',row[j],'bits at version',v,'two readers passed')
    assert [min(col) for col in zip(*prices)]==[283,315,317]
    text,raw,direct,base=cases[0]
    assert (len(text),len(raw),len(stream(6,base)))==(15,21,528)
    assert [len(stream(4,[s])) for s in direct]==[40,40,40,67,96]
    for level,u,w in zip('LMQH',[4,4,5,6],[3,3,4,4],strict=True):
        for kind,plan in [('matched-base',base),('direct',direct)]:
            v=next(i for i in range(1,41) if len(stream(i,plan))<=capacity(i,level))
            (folder/f'{level}-{kind}.png').write_bytes(render(text,raw,level,v,plan))
        for kind,flag,v,bits in [('base',False,u,480),('expanded',True,w,283)]:
            chosen,plan,png=certify(text,raw,level,flag)
            assert chosen==v and plan.bits==bits
            assert capacity(v-1,level)<bits<=capacity(v,level)
            (folder/f'{level}-{kind}.png').write_bytes(png)
        print(level,'optimized base',u,480,'expanded',w,283,'two readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
