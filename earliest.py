"""Attainment of the first-savings bounds in EARLIEST.md."""
from pathlib import Path

from cuts import proofs
from emit import render
from earliest_dp import copyable
from optimize import band_of, capacity, certify, solve
from paired import declared, first, js_options
from projection import js, units
from queue_cost import read
from transfer_floor import window

OUT = Path(__file__).resolve().parent/'out'/'earliest'
CASES = (
    ('”±±÷≤●●♂♂｡癸聖邹梨鞜娃坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f18189a1e1a1e1a190b9d7de979ce8dfcddec0a4c0a4dbd69486'
     'c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6e3b69a7ccdd5baaabaaae4f0d1c2e6af'
     '94e4baa5',
     (1349, 1477, 1521), (1329, 1457, 1513), (('L', 8, 8), ('Q', 12, 12))),
    ('”±±÷≤●●♂♂｡癸癸癸帷聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1b9efb9efe1a1e1a190b9d7de979ceefee8dfcdde'
     'a95bc0a4c0a4dbd69486c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3b6'
     '9a7ccdd5baaabaaae4f0d1c2e6af94e4baa5',
     (1740, 1915, 1977), (1552, 1711, 1773), (('L', 9, 8),)),
    ('”±±÷≤●●♂♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f1a1f18189a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4'
     'dbd69486c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3b69a7ccdd5baaa'
     'baaae4f0d1c2e6af94e4baa5',
     (1577, 1735, 1789), (1454, 1603, 1663), (('M', 11, 9),)),
    ('”±±÷≤●●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4dbd6'
     '9486c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3b69a7ccdd5baaabaaa'
     'e4f0d1c2e6af94e4baa5',
     (1540, 1696, 1748), (1429, 1576, 1634), (('Q', 13, 12), ('H', 15, 14))),
)


def lead(text,plan):
    """Verify the maximum completed lead on the actual paired route."""
    p,q,prev,i = b'','',None,0
    gaps = []
    for e,m,x in plan.segments:
        assert not p or prev==e
        prev = e
        while x:
            c = text[i]
            byte,native = js_options(c)
            w = byte[e] if m==4 else dict(native)[m]
            assert x.startswith(w) and copyable(c,w)
            t,p = read(e,p,w)
            assert (q+t).startswith(c)
            q = (q+t)[1:]
            gaps.append(len(q))
            x = x[len(w):]
            i += 1
    assert max(gaps)==1 and i==len(text) and not p and not q


def check(text,hex_data,old,new,levels):
    raw = bytes.fromhex(hex_data)
    assert text[0]=='”' and raw[0]==0xa1 and (1,3) not in units(raw[:4])[text[0]]
    assert js(text,raw)['implicit'] is None
    assert old==tuple(d['bits'] for d in proofs(text,raw))
    assert old==tuple(solve(text,raw,b).bits for b in range(3))
    assert new==tuple(declared(text,raw,b).bits for b in range(3))
    ends,largest = window((text,raw))
    assert ends=={(0,0):new}
    print(len(text),'scalars',len(raw),'bytes',old,new,'largest block',largest,flush=True)
    if len(text)==42:
        for name,solver,bits in (('previous',solve,1521),('paired',declared,1513)):
            plan = solver(text,raw,2)
            assert plan.bits==bits
            png = render(text,raw,'H',27,plan.segments)
            (OUT/f'42-wide-H-{name}.png').write_bytes(png)
            print('H',name,27,bits,'fixed wide version, both readers',flush=True)
    for level,a,b in levels:
        for name,emit,want,prices in (('previous',certify,a,old),('paired',first,b,new)):
            v,plan,png = emit(text,raw,level)
            assert v==want and prices[band_of(v)]==plan.bits<=capacity(v,level)
            assert all(prices[band_of(i)]>capacity(i,level) for i in range(1,v))
            if name=='paired':
                lead(text,plan)
            out = OUT/f'{len(text)}-{level}-{name}'
            out.with_suffix('.png').write_bytes(png)
            out.with_suffix('.txt').write_text(text+'\n'+hex_data+'\n'+''.join(
                f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
            print(level,name,v,plan.bits,'spare',capacity(v,level)-plan.bits,
                  'both readers',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    for level,minimum in zip('LMQH',(8,9,12,14),strict=True):
        for v in range(1,minimum):
            assert capacity(v,level)<(1329,1457)[band_of(v)]
    for case in CASES:
        check(*case)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
