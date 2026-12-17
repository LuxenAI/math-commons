"""No ECI and equal clean text force equal scalar boundaries. See CORE_AUTO_ALIGN.md."""
from collections import Counter
from itertools import chain

from block_floor import valid
from core_floor import js
from joint_floor import whole
from mappings import PLAIN
from optimize import offers
from source_eci import single

SMALL = 'ｯ'
BOM = bytes.fromhex('efbbbf')


def native():
    hanzi = [(13,0,bytes((a,b))) for a in (*range(0xa1,0xab),*range(0xb0,0xfb))
             for b in range(0xa1,0xff)]
    kanji = [(8,0,bytes((a,b))) for a in (*range(0x81,0xa0),*range(0xe0,0xec))
             for b in range(0x40,0xfd) if b!=127 and (a,b)<=(0xeb,0xbf)]
    counts = Counter()
    extra = []
    for (m,_,w),c in js(hanzi+kanji):
        cpp = whole(32 if m==13 else 20,w)
        odd = m==13 and 0xa5<=w[0]<=0xaa
        if odd:
            counts['split'] += 1
            assert not c or not valid(c)
        assert c and SMALL not in c and SMALL not in cpp
        if valid(c):
            assert len(c)==1
        if valid(cpp):
            assert len(cpp)==1
        if valid(c) and c==cpp:
            counts[m] += 1
            if m==13:
                assert PLAIN[c]==w
            if not any(e>0 for e,_ in offers(c,True).get(w,())):
                extra.append((c,m,w.hex()))
    assert counts=={13:7117,8:6872,'split':564}
    assert ''.join(c for c,m,h in extra)=='—ⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ€'
    print('Shared Hanzi and Kanji, rejected A5-AA',counts[13],counts[8],counts['split'])
    print('Shared native cells without a positive offer',extra)


def shifts():
    pairs = (n.to_bytes(2,'big') for n in range(65536))
    words = {}
    for w in chain((bytes([n]) for n in range(256)),pairs):
        c = single(20,w)
        if c and valid(c):
            words[w] = c
    assert Counter(map(len,words))=={1:158,2:6879}
    latin = {w[0]:c for (_,_,w),c in js([(4,3,bytes([n])) for n in range(256)])}
    assert all(len(c)==1 and c!=SMALL for c in latin.values())
    assert all(latin[w[0]]!=c for w,c in words.items() if not w.isascii())
    assert all(single(3,bytes([n]))==chr(n) for n in range(256) if valid(chr(n)))
    assert all(len(c)==1 and c!='\ufffd' for c in latin.values())
    jis = {w:c for (_,_,w),c in js([(4,20,w) for w in words])}
    assert all(len(c)==1 for c in jis.values())
    assert [w for w,c in jis.items() if c==SMALL]==[b'\xaf']
    assert all(c!=SMALL or w==b'\xaf' for w,c in words.items())
    shared = {w for w,c in words.items() if c==jis[w]}
    assert all((20,4) in offers(words[w],True).get(w,()) for w in shared)
    overlaps = []
    for w,c in words.items():
        if w.isascii():
            continue
        u = c.encode('utf8')
        if w.startswith(u) or u.startswith(w):
            overlaps.append((c,w.hex(),u.hex()))
    assert overlaps==[('鬯','e9ac','e9acaf')]
    assert whole(20,bytes.fromhex('e9acaf'))=='鬯'+SMALL
    assert SMALL.encode()==bytes.fromhex('efbdaf')
    assert single(20,b'\xbd')=='ｽ' and single(20,b'\xaf')==SMALL
    assert all(single(20,b'\xef'+bytes([b])) is None for b in range(256))
    assert single(20,b'\xef') is None
    print('Clean C++ Shift JIS tokens, shared with JS',len(words),len(shared))
    print('High-byte prefixes shared with UTF-8',overlaps)
    print('The trailing AF contributes an extra U+FF6F.')


def bom():
    assert single(26,BOM)=='\ufeff'
    controls = [BOM,BOM*2,b'A'+BOM,b'\xf0\x9f\x99\x82']
    assert [c for _,c in js([(4,26,w) for w in controls])]==['','\ufeff','A\ufeff','🙂']
    print('UTF-8 BOM and supplementary controls passed.')


def check():
    native()
    shifts()
    bom()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
