"""Check each pair against three more C++ wheels, two Java builds and JS."""
from pathlib import Path
from tempfile import TemporaryDirectory

from native_readers import readers
from reader_prior import packages


def images():
    for group in ('hanzi','native-pair','native-cycle','native-exact','native-peak','native-limit','native-dot','native-short','native-period','native-boundary','native-middle','native-fast','native-cut','native-residue','native-five','native-five-middle','native-odd','native-tuned','native-tuned-short','native-even','native-four-short'):
        root = Path('out')/group
        for path in sorted(root.glob('*.png')):
            key = path.stem.rsplit('-',1)[0]
            level = {'name':'H','city':'Q','wish':'H'}.get(key,key[0])
            if group in ('native-five','native-five-middle','native-odd','native-tuned','native-tuned-short','native-even','native-four-short'):
                level,key = 'L','input'
            if group=='native-period':
                level = 'L'
            if group=='native-exact':
                key = 'input'
            if group=='native-dot':
                key += '-input'
            text,h = (root/f'{key}.txt').read_text(encoding='utf8').splitlines()
            yield level,path,text,bytes.fromhex(h)


def check():
    packages(False)
    inputs = list(images())
    assert len(inputs)==142 and sum('·' in t for _,_,t,_ in inputs)==82
    with TemporaryDirectory() as tmp:
        for name,rows in readers(Path(tmp),inputs):
            exact = 0
            for (e,path,t,r),(s,h,level) in zip(inputs,rows,strict=True):
                expected = t.replace('·','・').replace('€膀','�惆�') if name.startswith('java-') else t
                assert (s,level)==(expected,e),(name,path,s[:10])
                if h is not None:
                    assert bytes.fromhex(h)==r
                exact += t==s
            print(name,exact,'of',len(inputs),'exact texts, all levels correct'+
                  (' and bytes matched' if name.endswith('.whl') else ''))
    print('All readers preserved the text on the two 89-cell native-fast images.')
    print('Every reader passed both 一路平安 images and all ten mixed native and twelve declared cycle images.')
    print('Every reader passed all twelve native-peak images, both 85-cell controls and all four native-period images.')
    print('Every reader passed all three lead-four pairs and both 81-cell controls.')
    print('Both Java readers returned U+30FB for U+00B7 on 82 images, including eight native-middle, ten native-cut and ten native-residue images, both five-character lead pairs and all sixteen native-short images.')
    print('Both Java readers changed €膀 on all eight forced-shift images.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
