"""Fixed Unicode, variable payload comparisons and independent floors."""
from pathlib import Path

import emit
import free_floor
import prefixed
import text_qr
from check_prefixed import CASES
from optimize import HEADER, band_of, capacity

OUT = Path('out/text-qr')
EXAMPLES = (
    ('url','L','https://example.com/café/東京駅',3,2,263),
    ('station','Q','新宿駅南口集合',3,1,103),
    ('hello','Q','สวัสดีครับ',3,1,104),
    ('address','H','東京都千代田区丸の内1-9-1',5,3,183),
    ('museum','M','https://example.org/北京市/故宫博物院',4,3,309),
)


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    for (e,v,p,(t,h),bits),k in zip(CASES,(6,6,8,10,17),strict=True):
        text = p+t
        old = Path('out/prefixed')/f'{v}-{e}-prefixed.png'
        raw = p.encode('latin1')+bytes.fromhex(h)
        emit.verify(old.read_bytes(),text,raw,e,v)
        check(f'{v}-{e}',e,text,v,bits,k,free_floor.EXPECTED[e,v][0][band_of(k)],raw)
    for name,e,text,v,k,want in EXAMPLES:
        raw = text.encode()
        s = [(0,4,raw)]
        png = emit.render(text,raw,e,v,s)
        bits = len(emit.stream(v,s))
        assert all(HEADER[4][band_of(i)]+8*len(raw)>capacity(i,e) for i in range(1,v))
        v0,plan,_ = prefixed.first(text,raw,e)
        assert (v0,plan.bits)==(v,bits)
        (OUT/(name+'-utf8.png')).write_bytes(png)
        (OUT/(name+'-utf8.txt')).write_text(text+'\n'+raw.hex()+'\n')
        check(name,e,text,v,bits,k,want,raw)


def check(name,e,text,v,bits,k,want,raw):
    costs = free_floor.lower(text)[0]
    assert costs==tuple(next(text_qr.plans(text,b)).bits for b in range(3))
    assert all(costs[band_of(i)]>capacity(i,e) for i in range(1,k))
    result = text_qr.first(text,e)
    assert result.version==k and result.plan.bits==costs[band_of(k)]==want
    assert raw!=result.raw
    (OUT/(name+'.png')).write_bytes(result.png)
    (OUT/(name+'.txt')).write_text(text+'\n'+result.raw.hex()+'\n'+''.join(
        f'{e} {m} {x.hex()}\n' for e,m,x in result.plan.segments))
    ratio = 1-((17+4*k)/(17+4*v))**2
    print(name,e,v,bits,len(raw),'to',k,want,len(result.raw),'bytes',
          f'{100*ratio:.4f}%','all floors',costs,'both readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
