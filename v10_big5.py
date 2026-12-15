"""A 350-bit version-5-H encoding with a version-10-H base. See VER10.md."""
from cuts import factors, proofs
from optimize import capacity, certify, solve
from projection import floor

def example(level='H'):
    assert level=='H'
    prefix = 'ط·‘'
    middle = '丑恕‘'
    tail = '€Ў„€ЎцЎіЎГЎУЎг°°ААРЏ'
    text = prefix + middle + tail
    raw = bytes.fromhex('d8b7a1a4a1ae') + middle.encode('big5') + tail.encode('cp1251')
    return text, raw

def verify():
    text, raw = example()
    assert raw.hex() == 'd8b7a1a4a1aea4a1aea4a1a588a18488a1f6a1b3a1c3a1d3a1e3b0b0c0c0d08f'
    v, base, _ = certify(text, raw, 'H', False)
    w, expanded, _ = certify(text, raw, 'H', True)
    assert (v, w, base.bits, expanded.bits) == (10, 5, 973, 350)
    assert solve(text, raw, 0, False).bits == 805
    assert [p['bits'] for p in proofs(text, raw, False)][:2] == [805, 973]
    assert 805 > capacity(9, 'H') and 973 <= capacity(10, 'H')
    assert capacity(4, 'H') < 350 <= capacity(5, 'H')
    assert floor(text, raw, 0) == 350 == 40 + 28 + 2*13 + 24 + 6*8 + 24 + 20*8
    assert [(e,m,b.hex()) for e,m,b in expanded.segments] == [
        (26,4,'d8b7'), (30,13,'a1a4a1ae'), (28,4,'a4a1aea4a1a5'),
        (22,4,'88a18488a1f6a1b3a1c3a1d3a1e3b0b0c0c0d08f')]
    assert [sum(1 for _,m,_ in base.segments if m==mode) for mode in [4,8,13]]==[20,1,2]
    assert all(len(data)==2 for _,m,data in base.segments if m==13)
    assert base.bits-805==8*20+2*(1+2)+2
    paths = list(factors(text, raw, False))
    assert len(paths)==1
    for _, words in paths:
        for i, j, residual in ((2,4,'a1a4'),(3,6,'a4a1ae'),(6,12,'a4a1a5')):
            n = sum(len(b) for b,_ in words[:i])
            assert raw[n:j].hex() == residual, (i,j,raw[n:j].hex())
    print('H', 805, base.bits, expanded.bits, v, w)

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
