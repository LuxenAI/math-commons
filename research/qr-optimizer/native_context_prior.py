"""Compare three new examples against Segno under automatic decoding."""
from pathlib import Path

from native_pair import encode
from native_tuned_prior import check
from optimize import capacity

ROOT = Path(__file__).resolve().parent
CASES = (('native-boundary/L-39',21,6999),('native-boundary/L-40',21,7401),
         ('native-five/input',23,8752))


def verify():
    output = ROOT/'out'/'native-automatic'
    output.mkdir(exist_ok=True,parents=True)
    for source,version,bits in CASES:
        text,h = (ROOT/'out'/(source+'.txt')).read_text(encoding='utf8').splitlines()
        v,plan,image = encode(text,bytes.fromhex(h),'L')
        assert (v,plan.bits)==(version,bits)
        assert all(e==0 for e,m,w in plan.segments)
        assert capacity(v-1,'L')<bits<=capacity(v,'L')
        name = 'five' if 'five' in source else source.split('/')[-1]
        (output/f'{name}.png').write_bytes(image)
        print(source,'automatic',v,'L',bits,'spare',capacity(v,'L')-bits)
    check([source for source,_,_ in CASES])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
