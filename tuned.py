"""Two-character cycles with a shorter exit and width-specific examples."""
from fractions import Fraction
from pathlib import Path

from cuts import proofs
from five_versions import sample
from optimize import band_of, capacity, certify, solve
from paired import declared, first
from projection import js, units
from pulse import BODY
from transfer_floor import window


OUT = Path('out/tuned')
HEAD = ('€”±腽鋺琥噫剡每藩·×·≠·☆·∵·◆·↑·∥·♂·■·←·∩·℃',
        bytes.fromhex('80a1b1817debf0e7fae0e6e0e6d8dfc3bfb7aaa1a4a1c1a1a4a1d9a1a4a1ee'
                      'a1a4a1dfa1a4a1f4a150a1fca1a4a1cea1a4a1e1a1a4a1f6a1a4a1fba1a4a1c9a1a4a1e6'))
TAIL = ('·⊥”¤￥”↑膏§∥詮∫♂酆臧■酆臧←酆媛∩舫娟℃舫樽⊥舫愚￥陟大￥蠑偏蠑ぇ蠑之蠑裂蠑蹊蠑琰蠑梧弌星邯漯崖豈比亥',
        bytes.fromhex('a1a4a1cda1b1a1e8818fa1b1a1fcb8e0a1eca1ce914681e7a1e1f65abb4ea1f6f65aeab0'
                      'a1fbdbbae6c2a1c9afe9beeaa1e6afe9e9d7a1cdf4b3d3deefbfa5e8a091e5818ff4c6c6ab'
                      'f4c6a4a7f4c6d6aef4c6c1d1f4c6e6fcf4c6e7fce5bc8ce6989f90afbaaae4f0d1c2e6af94e4baa5'))
ROWS = (
    ('L',35,39,25,22064,10184),
    ('M',27,40,26,17744,8456),
    ('Q',14,37,25,10837,5733),
    ('H',10,37,26,8524,4744)
)


def pieces(level):
    t,r = HEAD
    u,v = TAIL
    if level=='H':
        t,r = t[1:],r[1:]
    if level=='Q':
        # The extra aligned cell between adjacent assignments uses the
        # same raw bytes as the preceding Kanji, here as Hanzi on 29.
        assert r[7:9]==bytes.fromhex('e7fa') and t[5]=='琥'
        t,r = t[:5]+'琥'+t[5:],r[:9]+r[7:9]+r[9:]
        assert u[13]=='酆' and v[26:28]==bytes.fromhex('f65a')
        v = v[:26]+'酆'.encode()+v[28:]
    return (t,r),BODY,(u,v)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    for level,n,a,b,x,y in ROWS:
        text,raw = sample(pieces(level),n)
        assert js(text,raw)['implicit'] is None
        assert (1,3) not in units(raw[:4])[text[0]]
        end,largest = window((text,raw))
        aligned = tuple(r['bits'] for r in proofs(text,raw))
        joint = end[0,0]
        assert aligned==tuple(solve(text,raw,i).bits for i in range(3))
        assert joint==tuple(declared(text,raw,i).bits for i in range(3))
        print(level,n,len(text),'scalars',len(raw),'bytes',aligned,joint,'max block',largest,flush=True)
        for name,build,v,prices,amount in (
                ('previous',certify,a,aligned,x),('paired',first,b,joint,y)):
            assert all(prices[band_of(w)]>capacity(w,level) for w in range(1,v))
            got,plan,png = build(text,raw,level)
            assert (got,plan.bits)==(v,amount) and amount==prices[band_of(v)]
            dest = OUT/f'{level}-{name}'
            dest.with_suffix('.png').write_bytes(png)
            dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
                f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
            print(name,got,amount,'spare',capacity(v,level)-amount,'both readers',flush=True)
        print('Area saved',f'{100*float(1-Fraction(4*b+17,4*a+17)**2):.6f}%',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
