"""Shorter Q and H witnesses at the transition to version 10.

The direct Hanzi construction in v10_further.py also works at Q and H.
After the expanded spelling emits D8 B7 A1 A4, the base has consumed
only D8 B7. The next n ordinary Hanzi leave four unmatched bytes.
The final t CP1251 scalars absorb them. The unpadded expanded price
is 40 + 41 + (28 + 13n) + (24 + 8t). The complete bytes and text are
fixed within each comparison. These are exact minima for the inputs
below and upper bounds on the minimum across inputs of base version 10.
"""
from cuts import factors, proofs
from optimize import capacity, certify, solve
from projection import floor


# Hanzi block, single-byte tail, residual before tail, narrow base,
# middle base and expanded prices. The two spaces in H are significant.
DATA = {
    'Q': (
        '”ぁ堡§ぁ欷∫ぁ窑÷ぁ瞻≌°＜°ˉ°', 'ЎҐ°‘А‘Р‘ББСџ',
        'a1a5a1e3', 1058, 1231, 463,
    ),
    'H': (
        '‘ぁ恕∷\u3000芊≤ˇ≤', 'ЎІЎмЎВ§Ё§ЈВВ\u00a0',
        'a1a6a1dc', 806, 956, 354,
    ),
}


def example(level):
    block, tail = DATA[level][:2]
    text = 'ط·' + block + tail
    raw = bytes.fromhex('d8b7a1a4') + block.encode('gb2312') + tail.encode('cp1251')
    return text, raw


def verify():
    for level, (block, tail, q, x, z, y) in DATA.items():
        text, raw = example(level)
        v, base, _ = certify(text, raw, level, False)
        w, expanded, _ = certify(text, raw, level, True)
        assert (v, w, base.bits, expanded.bits) == (10, 5, z, y)
        assert solve(text, raw, 0, False).bits == x
        assert [p['bits'] for p in proofs(text, raw, False)][:2] == [x, z]
        assert x > capacity(9, level) and z <= capacity(10, level)
        assert capacity(4, level) < y <= capacity(5, level)
        assert y == 133 + 13*len(block) + 8*len(tail) == floor(text, raw, 0)
        assert [(e, m) for e, m, _ in expanded.segments] == [
            (26, 4), (30, 13), (29, 13), (22, 4)]

        # Narrow the middle-width plan, using Byte for one-cell Hanzi.
        assert all(m == 4 or (e, m) == (29, 13) for e, m, _ in base.segments)
        assert z-x == sum(8 if m == 4 else 2 + int(len(b) == 2)
                          for _, m, b in base.segments)
        for _, words in factors(text, raw, False):
            i = sum(len(d) for d, _ in words[:2])
            j = sum(len(d) for d, _ in words[:2+len(block)])
            assert raw[i:4] == b'\xa1\xa4'
            assert raw[j:4+2*len(block)] == bytes.fromhex(q)
        print(level, x, z, y, v, w, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
