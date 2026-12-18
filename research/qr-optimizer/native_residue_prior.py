"""Automatic Segno controls for four L examples from the remainder search."""
from native_pair import encode
from native_residue import OUT
from native_tuned_prior import check

CASES = {'L-37':(20,6426), 'L-40':(21,7399), 'L-40-one':(21,7419)}


def verify():
    target = OUT.parent/'native-automatic'
    target.mkdir(exist_ok=True,parents=True)
    for tag,(v,y) in CASES.items():
        text,h = (OUT/f'{tag}.txt').read_text(encoding='utf8').splitlines()
        k,plan,png = encode(text,bytes.fromhex(h),'L')
        assert all(e==0 for e,m,w in plan.segments)
        assert (k,plan.bits)==(v,y)
        (target/f'residue-{tag}.png').write_bytes(png)
        print(tag,'automatic',k,'L',plan.bits)
    text,h = (OUT.parent/'native-cut/L-40.txt').read_text(encoding='utf8').splitlines()
    k,plan,png = encode(text,bytes.fromhex(h),'L')
    assert all(e==0 for e,m,w in plan.segments)
    assert (k,plan.bits)==(21,7361)
    (target/'cut-L-40.png').write_bytes(png)
    print('cut-L-40 automatic',k,'L',plan.bits)
    check(['native-residue/'+tag for tag in CASES]+['native-cut/L-40'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
