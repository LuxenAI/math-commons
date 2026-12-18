"""Check zero-block parity and interleaving for every Model 2 layout."""
from pathlib import Path

from qrcode import base, util

from emit import LEVELS, _codewords, render


def product(a,b):
    """Polynomial-basis multiplication in GF(256), independent of qrcode."""
    result = 0
    while b:
        if b&1:
            result ^= a
        b >>= 1
        a <<= 1
        if a&256:
            a ^= 0x11d
    return result


def check(data,blocks):
    buffer = util.BitBuffer()
    for chunk,block in zip(data,blocks,strict=True):
        assert len(chunk)==block.data_count
        for c in chunk:
            buffer.put(c,8)
    result = _codewords(buffer,blocks)
    assert len(result)==sum(b.total_count for b in blocks)
    if all(map(any,data)):
        assert result==util.create_bytes(buffer,blocks)
    # Invert interleaving by explicit row and column indices.
    parity = [b.total_count-b.data_count for b in blocks]
    assert len(set(parity))==1
    out = [[] for _ in blocks]
    it = iter(result)
    for j in range(max(b.data_count for b in blocks)):
        for i,b in enumerate(blocks):
            if j<b.data_count:
                assert data[i][j]==next(it)
    for _ in range(parity[0]):
        for row in out:
            row.append(next(it))
    assert next(it,None) is None
    for chunk,row in zip(data,out,strict=True):
        if not any(chunk):
            assert not any(row)
        word = chunk+row
        for table in MULT[:len(row)]:
            value = 0
            for coefficient in word:
                value = table[value]^coefficient
            assert value==0


def powers():
    a = 1
    for _ in range(30):
        yield bytes(product(a,b) for b in range(256))
        a = product(a,2)


MULT = tuple(powers())


def verify():
    cases = counts = mixed = 0
    for v in range(1,41):
        for level in 'LMQH':
            blocks = base.rs_blocks(v,LEVELS[level])
            data = [[(i*79+j*29+v)%255+1 for j in range(b.data_count)]
                    for i,b in enumerate(blocks)]
            zeros = [[0]*b.data_count for b in blocks]
            assert max(b.total_count-b.data_count for b in blocks)<=len(MULT)
            check(data,blocks)
            check(zeros,blocks)
            if len(blocks)>1:
                check([row if i%2 else zeros[i] for i,row in enumerate(data)],blocks)
                check([zeros[i] if i%2 else row for i,row in enumerate(data)],blocks)
                mixed+=1
                counts+=2*len(blocks)
            cases+=1
            counts+=2*len(blocks)
    assert cases==160
    print(cases,'layouts with ordinary and zero inputs,',mixed,'with mixed inputs')
    print(counts,'blocks independently checked at all generator roots')
    # An ordinary Numeric symbol whose payload spans several zero blocks.
    raw = b'0'*652
    png = render(raw.decode('ascii'),raw,'L',10,[(0,1,raw)])
    folder = Path('out/zero-blocks')
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'652-L.png').write_bytes(png)
    print('652 zeros, version 10-L, both readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
