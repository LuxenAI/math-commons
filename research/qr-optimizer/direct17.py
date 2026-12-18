"""Sharp local charges when C directly follows S in reverse. See DIRECT17.md."""
from math import inf

from mappings import CODECS, HANZI, units
from pair_l import checked_distances
from reverse_hanzi import shared_tail
from reverse_shrink import catalogue, exclude, DOT
from round_price import passes


def entry(c, wrap):
    """Arbitrary bytes, the reversed dot, complete shared pairs or ASCII."""
    assert not wrap
    yield 0, 0
    if c == 0xa4:
        yield 0, 1
    yield from shared_tail(c)
    if c == 0:
        yield 2, 2


def example(words, expected):
    # Read C in physical order, starting at its terminal.
    # The first m bytes of the base form the expanded C body.
    xs = list(map(bytes.fromhex, words.split()))
    data = b''.join(xs)
    body = data[:len(xs)]
    text = body.decode(CODECS[22])
    assert len(text) == len(xs)
    q = b''
    last = m = d = u = 0
    for c, x, b in zip(text, xs, body, strict=True):
        y = bytes([b])
        assert units(c)[22] == y if not c.isascii() else x == y
        assert (q+x).startswith(y)
        q = (q+x)[1:]
        assert q
        if c.isascii():
            continue
        choices = units(c)
        mask = sum(1 << p for p, word in choices.items() if word == x)
        assert mask
        m += 1
        d += len(x)-1-int(len(x) == 2 and x in (HANZI.get(c), choices.get(20)))
        u += bool(last & mask)
        last = (last & mask) or mask
    assert q.startswith(DOT) and data == body + q
    assert (m, d, u) == expected, (m, d, u)
    # Check a dot directly before C in scan order. Its base word is B7.
    before = b'\xb7' + q[:1:-1]
    assert before + DOT[::-1] == b'\xb7' + q[::-1]
    assert b'\xb7' in units('·').values()
    print('C words, d and joins', m, d, u, 'ASCII', len(xs)-m,
          'entry in scan order', q[::-1].hex(), 'expanded C', body.hex(), flush=True)


def verify():
    seed, pages = catalogue()
    eligible = {}
    for p, row in pages.items():
        costs = [(x[::-1], a, d) for a, rs in row.items() for x, _, d in rs]
        # Allow a strict crossing as an ordinary shortening on its page.
        extra = [(x[:2], a, d) for x, a, d in costs if len(x) == 3 and x[1] == a]
        _, pairs = checked_distances(costs + extra)
        if seed in pairs:
            assert not extra
            eligible[p] = pairs[seed]
    assert eligible == {7: 6, 21: 8, 22: 5, 23: 9}
    print('Candidate assignments and minimum d by pairs', eligible, flush=True)
    for p, expected in [(7, 26), (21, inf), (22, 17), (23, 37)]:
        moves = [(x[::-1], bytes([a]), d) for a, rs in pages[p].items() for x, _, d in rs]
        count = passes(moves, False, 42, None, edges_for=entry, states=6)
        assert count == expected, (p, count)
        print('C page', p, 'ordered minimum through 42', count, flush=True)
    assert exclude(7, pages[7], 6, project=True) == 193
    assert exclude(22, pages[22], 6, project=True) == 190973
    example('d0a0 c2a0 a7a3 a0 a7 d088 a0 a7 c0 88 a0 a7 a7a1 a4 a0 8198 8198',
            (17, 5, 7))
    example('d0a0 a0 c2a0 a7a3 a0 a1ec d088 a0 d08e 847d c0 88 c2a0 c0 8e a5 '
            '7d a7a1 a4 8442 a0 8440 ab a5 7d a1ec', (24, 7, 0))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
