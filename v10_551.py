"""The sharp 551-bit result at 10-M. See 551_M.md."""
from pathlib import Path

from cuts import proofs
from emit import stream
from expanded_prices import FLOORS
from optimize import band_of, capacity, certify, solve
from paired import declared
from projection import floor, js, units
from transfer_floor import window


OUT = Path('out/551-M')
TEXT = '啊”北±±”馈±馈‘览”‘览§‘ĄĄ§ˇŽ”¨·Ў§ЎА€ЎАР€ЎРЈЎУЎг°АРЏ'
SEGMENTS = (
    (29,13,bytes.fromhex('b0a1a1b1b1b1a1c0a1c0a1b1c0a1a1c0c0a1a1aec0c0a1b1a1aec0c0a1eca1ae')),
    (4,4,bytes.fromhex('a1a1a7b7ae')),
    (30,13,bytes.fromhex('a1b1a1a7a1a4')),
    (22,4,bytes.fromhex('a1a7a1c088a1c0d088a1d0a3a1d3a1e3b0c0d08f')),
)


def example(level):
    if level!='M':
        raise ValueError('The sharp price is for M')
    return TEXT,b''.join(x for _,_,x in SEGMENTS)


def verify():
    text,raw = example('M')
    OUT.mkdir(exist_ok=True,parents=True)
    assert len(text)==44 and len(raw)==63
    assert solve(text[1:],raw[2:],0,False).bits==1422
    assert [len(x) for _,_,x in SEGMENTS]==[32,5,6,20]
    assert 4*12+2*16+2*12+19*13+25*8==551==FLOORS['M']
    assert js(text,raw)['implicit'] is None
    assert (1,3) not in units(raw[:4])[text[0]]
    want = (551,571,575)
    assert tuple(len(stream(v,SEGMENTS)) for v in (1,10,27))==want
    assert tuple(floor(text,raw,j) for j in range(3))==want
    assert tuple(declared(text,raw,j).bits for j in range(3))==want
    ends,size = window((text,raw))
    assert ends=={(0,0):want}
    print('Window prices',ends,'longest block',size,flush=True)
    for expanded,prices,v in ((False,(1462,1726,1748),10),(True,want,5)):
        name = 'expanded' if expanded else 'strict'
        assert tuple(solve(text,raw,j,expanded).bits for j in range(3))==prices
        assert tuple(p['bits'] for p in proofs(text,raw,expanded))==prices
        got,plan,png = certify(text,raw,'M',expanded)
        assert got==v and prices[band_of(v)]==plan.bits<=capacity(v,'M')
        assert all(prices[band_of(i)]>capacity(i,'M') for i in range(1,v))
        if expanded:
            assert tuple(plan.segments)==SEGMENTS
        (OUT/(name+'.png')).write_bytes(png)
        (OUT/(name+'.txt')).write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {data.hex()}\n' for e,m,data in plan.segments))
        print(name,prices,'version',v,'M spare',capacity(v,'M')-plan.bits,'both readers',flush=True)
    print('44 scalars, 63 bytes. Strict 10-M minimum reaches the 551-bit expanded floor.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
