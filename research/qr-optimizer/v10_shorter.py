"""Shorter fixed-level 10 to 5 witnesses, with exact prices on these inputs.

After 12 scalars the expanded spelling is one byte ahead, leaving E3.
For 沣 use E3 E3 on both sides. For 蜚 the base Big5 word E3 F2 and
expanded Hanzi word F2 E3 leave E3 again. Alternation permits many base
declarations while all expanded cells fit one Hanzi segment. On L the
final cell 肭 uses Shift JIS E3 EB in native Kanji and Hanzi EB C7,
leaving C7. This saves six bits of header growth versus a Byte segment.

Let n count cells in this segment and s count all expanded single-byte
scalars (nine before the segment and the rest after). The fixed prefix
uses UTF-8 ط and two shared cells ·”. The two suffix pages close the
remaining byte. The exact expanded cost is 194 + 13n + 8s. The base
uses 1+n+s runs, including h one-cell Hanzi and k one-cell Kanji.
The narrow Byte cover costs 72+40n+32s. Repricing at narrow widths
saves 3k. Moving to version 10 adds 8 per Byte, 3 per Hanzi (now
cheaper than Byte), and 2 per Kanji. The checks below prove the minima
for these two particular inputs. They make no cross-input optimality claim.
"""
from cuts import factors, proofs
from optimize import capacity, certify, solve
from projection import floor


EXPECTED = {
    # n, s, h, k, narrow base, middle base, expanded
    'L': (28, 21, 14, 1, 1861, 2185, 726),
    'M': (22, 16, 11, 0, 1464, 1721, 608),
}


def example(level):
    prefix = 'ط·”¤§¤ГГУУгг'
    raw = bytes.fromhex('d8b7a1a4a1b1') + prefix[3:].encode('cp1251')
    if level == 'L':
        block = '沣蜚'*13 + '沣肭'
        a, b = 'ĮĒ' + 'ŠŠĐ'*3, 'Џ'
        tail = a.encode('iso8859_4') + b.encode('cp1251')
    elif level == 'M':
        block = '蜚沣'*11
        a, b = 'уггУУ', 'Ćø'
        tail = a.encode('iso8859_5') + b.encode('iso8859_13')
    else:
        raise ValueError(level)
    return prefix+block+a+b, raw+block.encode('gb2312')+tail


def verify():
    for level, (n, s, h, k, x, z, y) in EXPECTED.items():
        text, raw = example(level)
        assert len(text) == 3+n+s and len(raw) == 6+2*n+s
        assert x == 72+40*n+32*s-3*k
        assert z-x == 8*(1+n+s)-5*h-6*k
        assert y == 194+13*n+8*s
        assert x > capacity(9, level) and z <= capacity(10, level)
        assert capacity(4, level) < y <= capacity(5, level)

        v, base, _ = certify(text, raw, level, False)
        w, expanded, _ = certify(text, raw, level, True)
        assert (v, w, base.bits, expanded.bits) == (10, 5, z, y)
        assert solve(text, raw, 0, False).bits == x
        assert len(base.segments) == 1+n+s
        native = [(a, m, len(b)) for a, m, b in base.segments if m != 4]
        assert native == [(29, 13, 2)]*h + [(20, 8, 2)]*k
        assert floor(text, raw, 0) == y
        assert [item['bits'] for item in proofs(text, raw, False)][:2] == [x, z]
        for _, words in factors(text, raw, False):
            i = sum(len(b) for b, _ in words[:12])
            j = i + sum(len(b) for b, _ in words[12:12+n])
            assert raw[i:15] == b'\xe3'
            assert raw[j:15+2*n] == (b'\xc7' if k else b'\xe3')
        print(level, x, z, y, v, w, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
