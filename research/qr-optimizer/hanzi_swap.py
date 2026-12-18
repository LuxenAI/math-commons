"""Fixed-payload version 10 witnesses with ordinary Hanzi before shared Hanzi.

See HANZI_SWAP.md. The search that selected the inputs was heuristic.
Verification needs only the prescribed segment data below.
"""
from pathlib import Path

from cuts import factors, proofs
from mappings import CODECS
from optimize import capacity, certify, solve
from projection import floor


# Byte page and bytes, ordinary Hanzi, shared Hanzi, UTF-8, residual after
# the first segment, narrow and middle base prices, narrow expanded price.
DATA = {
    'Q': (
        15, 'a1b1b1a1c0a1a8a1a1b1a8a1a8a1a1',
        'c0d8a1b1d8a1b1a1c0d8a1d8a1c1a1c0d8a1d8d7b1d8',
        'a1a4', 'c2b1d8b7c2b1d8b1d19f',
        'c0d8a1b1d8a1b1a1', 1062, 1230, 460,
    ),
}


def groups(level):
    page, c, g, s, u = DATA[level][:5]
    return ((page, 4, bytes.fromhex(c)), (29, 13, bytes.fromhex(g)),
            (30, 13, bytes.fromhex(s)), (26, 4, bytes.fromhex(u)))


def example(level):
    parts = groups(level)
    text = ''.join(data.decode('euc_kr' if page == 30 else CODECS[page])
                   for page, _, data in parts)
    raw = b''.join(data for _, _, data in parts)
    return text, raw


def verify():
    directory = Path('out/swap')
    directory.mkdir(parents=True, exist_ok=True)
    for level, row in DATA.items():
        text, raw = example(level)
        residual, x, z, y = row[-4:]
        v, base, original = certify(text, raw, level, False)
        w, expanded, reduced = certify(text, raw, level, True)
        assert (v, w, base.bits, expanded.bits) == (10, 5, z, y)
        assert expanded.segments == groups(level)
        assert capacity(9, level) < x and z <= capacity(10, level)
        assert capacity(4, level) < y <= capacity(5, level)
        assert solve(text, raw, 0, False).bits == x
        assert [p['bits'] for p in proofs(text, raw, False)][:2] == [x, z]
        assert floor(text, raw, 0) == y
        c, g, s, u = [data for _, _, data in expanded.segments]
        assert y == 104 + 8*(len(c)+len(u)) + 13*((len(g)+len(s))//2)
        paths = list(factors(text, raw, False))
        assert len(paths) == 1
        for _, words in paths:
            i = len(c) + len(g)//2
            j = len(c) + len(g)
            cuts = [(len(c), len(c), residual), (i, j, 'a1a4c2b1d8'),
                    (i+1, j+2, 'c2b1d8b7')]
            for count, start, pending in cuts:
                end = sum(len(data) for data, _ in words[:count])
                assert raw[start:end].hex() == pending
        (directory/f'{level}-base.png').write_bytes(original)
        (directory/f'{level}-expanded.png').write_bytes(reduced)
        print(level, x, z, y, v, w, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
