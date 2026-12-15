"""Short direct-Hanzi witnesses at the 9/10 boundary.

Both expanded solutions use four segments. UTF-8 ط and the shared
Hanzi · cost 40 + 41 bits, including declarations. A run of n ECI 29
Hanzi then costs 28 + 13n, and t ECI 22 bytes cost 24 + 8t. The base
starts with two bytes D8 B7 for the same two scalars, so the pending
expanded bytes are A1 A4. The search used a forward run of Hanzi,
tracking base assignment intersections, then a CP1251 tail that closes
the pending bytes. This file needs only the winning inputs to verify
the results. There is no claim of exhaustive search.

For a middle-width base solution with B Byte, H Hanzi and K Kanji
segments, a narrow copy saves 8B + 2H + 2K bits. A one-cell ECI 29
Hanzi can save a further bit as a Byte segment under the same page.
For these witnesses the cuts certificate proves this price optimal.
"""
from cuts import factors, proofs
from optimize import capacity, certify, solve
from projection import floor


# Ordinary Hanzi text, CP1251 tail, residual after ordinary Hanzi,
# narrow base bits, middle base bits, expanded bits.
DATA = {
    'L': (
        '‘¤‘”琛恣梯№弟荨淼嗲№”嗲∮”猊±”漭±§漭‘馈',
        'мфЭЎЎА§фнЎ±§єн§Шнжэж§ц§іССџ',
        'ece4dda1aec0a1', 1859, 2187, 687,
    ),
    'M': (
        '”ぁ惜”惜”±惜§±洇§±荐§‘兰',
        'і§Ў®РјГАЎмГР§УРвРтРђААРРЏ',
        'f6a1eca1aec0bc', 1459, 1727, 554,
    ),
}


def example(level):
    a, b = DATA[level][:2]
    text = 'ط·' + a + b
    raw = bytes.fromhex('d8b7a1a4') + a.encode('gb2312') + b.encode('cp1251')
    return text, raw


def verify():
    for level, (a, b, residual, x, z, y) in DATA.items():
        text, raw = example(level)
        assert y == 133 + 13*len(a) + 8*len(b)
        assert x > capacity(9, level) and z <= capacity(10, level)
        assert capacity(4, level) < y <= capacity(5, level)

        v, base, _ = certify(text, raw, level, False)
        w, expanded, _ = certify(text, raw, level, True)
        assert (v, w, base.bits, expanded.bits) == (10, 5, z, y)
        assert [(e, m) for e, m, _ in expanded.segments] == [
            (26, 4), (30, 13), (29, 13), (22, 4)]
        assert solve(text, raw, 0, False).bits == x
        assert floor(text, raw, 0) == y
        assert [p['bits'] for p in proofs(text, raw, False)][:2] == [x, z]

        savings = 0
        for e, m, data in base.segments:
            assert m == 4 or (e, m) in ((29, 13), (20, 8))
            savings += 8 if m == 4 else 2 + int(m == 13 and len(data) == 2)
        assert z-x == savings
        for _, words in factors(text, raw, False):
            i = sum(len(d) for d, _ in words[:2])
            j = sum(len(d) for d, _ in words[:2+len(a)])
            assert raw[i:4] == b'\xa1\xa4'
            assert raw[j:4+2*len(a)] == bytes.fromhex(residual)
        print(level, x, z, y, v, w, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
