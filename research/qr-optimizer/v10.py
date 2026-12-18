"""Base version 10 witnesses. See VER10.md for the width argument."""
from optimize import certify, solve, capacity
from projection import floor
from cuts import proofs


# Capacity at v9, capacity at v10, X narrow, X middle, Y, base Byte
# segments at v10, native Hanzi segments at v10, one-cell Hanzi segments.
EXPECTED = {
    'L': (1856, 2192, 1872, 2153, 773, 28, 19, 19),
    'M': (1456, 1728, 1472, 1698, 643, 23, 14, 14),
    'Q': (1056, 1232, 1068, 1230, 494, 18, 8, 2),
    'H': (800, 976, 808, 964, 363, 18, 4, 4),
}


def shifted(n):
    text = 'ط·”¤§¤ГУг'
    raw = bytes.fromhex('d8b7a1a4a1b1a4a7a4c3d3e3')
    block = ('蜚沣'*n)[:n]
    text += block + 'гУø'
    raw += block.encode('gb2312') + bytes.fromhex('d3c3b8')
    return text, raw


def example(level):
    if level in ('Q', 'H'):
        native, tail = {
            'Q': ('”ぁ堡§ぁ欷∫ぁ窑÷ぁ陇”陇”¤””琛±§', 'иЎ±§и§ц§іСџ'),
            'H': ('”ぁ±ぁ”坤', 'ЎЎ±Р¤Ў§ФЎгЎг°°ААРРЏ'),
        }[level]
        return ('ط·'+native+tail,
                bytes.fromhex('d8b7a1a4')+native.encode('gb2312')+tail.encode('cp1251'))
    return shifted({'L': 39, 'M': 29}[level])


def verify():
    for level, expected in EXPECTED.items():
        args = example(level)
        x = solve(*args, 0, False).bits
        v, mid, _ = certify(*args, level, False)
        w, low, _ = certify(*args, level, True)
        c9, c10 = capacity(9, level), capacity(10, level)
        assert v == 10 and w == 5
        assert x > c9 and mid.bits <= c10
        assert capacity(4, level) < low.bits <= capacity(5, level)
        # Reprice the actual v10 spelling at narrow widths. One-cell
        # ECI 29 Hanzi segments can each save another bit as Byte.
        assert all(m == 4 or (a, m) == (29, 13) for a, m, _ in mid.segments)
        byte = sum(m == 4 for _, m, _ in mid.segments)
        hanzi = [raw for _, m, raw in mid.segments if m == 13]
        one = sum(len(raw) == 2 for raw in hanzi)
        assert mid.bits-x == 8*byte + 2*len(hanzi) + one < c10-c9
        assert (c9, c10, x, mid.bits, low.bits, byte, len(hanzi), one) == expected
        assert floor(*args, 0) == low.bits
        cert = list(proofs(*args, False))
        assert cert[0]['bits'] == x and cert[1]['bits'] == mid.bits
        print(level, x, mid.bits, low.bits, v, w, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
