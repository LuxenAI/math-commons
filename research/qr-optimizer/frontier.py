"""Sharp upper envelope of the saving for every version-one bit ceiling."""
from pathlib import Path
import json
from cuts import proofs
from optimize import certify,capacity
from projection import floor


POINTS=[
    (20,12,'｢'), (49,23,'｢山'), (62,24,'｢山海'), (69,35,'｢山｣'),
    (82,36,'｢山海｣'), (98,46,'｢山｣篇'), (111,47,'｢山海｣篇'),
    (118,58,'｢山･海｣'), (131,59,'｢山海･空｣'),
    (144,60,'｢山海･空港｣'), (147,69,'｢山･海｣篇')
]


def maximum(ceiling):
    # Unmarked S requests need 20 bits. A singleton H costs 29 but
    # recovers a bit on copying. Multiple H cells require at least 42.
    stack=[('',0,0)]
    savings=0
    while stack:
        types,cost,gain=stack.pop()
        if cost>ceiling:
            continue
        if 'S' in types:
            savings=max(savings,gain)
        if not types.endswith('S'):
            stack.append((types+'S',cost+20,gain+12))
        if not types.endswith('H'):
            stack.append((types+'H',cost+29,gain+11))
            stack.append((types+'H',cost+42,gain+12))
    return savings


def verify():
    dest=Path('out/steps')
    dest.mkdir(parents=True,exist_ok=True)
    points=[]
    for bits,gain,s in POINTS:
        raw=b''.join(c.encode('shift_jis' if c in '｢･｣' else 'gb2312') for c in s)
        level=next(e for e in 'HQML' if capacity(1,e)>=bits)
        assert floor(s,raw,0)==bits
        record={'bits':bits,'gain':gain,'text':s,'hex':raw.hex(),'level':level}
        for expanded in (False,True):
            v,plan,png=certify(s,raw,level,expanded)
            assert plan.bits==bits+(0 if expanded else gain)
            assert next(proofs(s,raw,expanded))['bits']==plan.bits
            tag='expanded' if expanded else 'base'
            record[tag]={'version':v,'bits':plan.bits,
                         'segments':[(e,m,x.hex()) for e,m,x in plan.segments]}
            (dest/f'{bits:03}-{tag}.png').write_bytes(png)
        print(level,bits+gain,bits,gain,s,flush=True)
        points.append(record)
    from search_labels import EDGE_LABELS
    for level,s,hex_data,x,y in EDGE_LABELS:
        raw=bytes.fromhex(hex_data)
        assert floor(s,raw,0)==y
        for flag in (False,True):
            v,plan,png=certify(s,raw,level,flag)
            assert v==(1 if flag else 2) and plan.bits==(y if flag else x)
            (dest/f'edge-{level}-{"expanded" if flag else "base"}.png').write_bytes(png)
    for ceiling in range(18,153):
        # The one-digit witness supplies the initial zero-gain step.
        expected=max([0]+[gain for y,gain,_ in POINTS if y<=ceiling])
        assert maximum(ceiling)==expected
    for flag in (False,True):
        assert certify('0',b'0','H',flag)[1].bits==18
    (dest/'steps.json').write_text(json.dumps(points,ensure_ascii=False,indent=1)+'\n')
    print('135 sharp ceilings, 11 positive steps')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    verify()
