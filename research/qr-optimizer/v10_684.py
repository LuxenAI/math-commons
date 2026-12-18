"""A 684-bit 10-L to 5-L witness and a sharp prefix bound. See 684_L.md."""
from collections import defaultdict
from pathlib import Path

from cuts import factors, packing, proofs, words
from emit import stream
from mappings import CODECS, HANZI, PLAIN, clean, units
from optimize import capacity, certify, solve
from projection import floor


G = bytes.fromhex(
    'a1a6a4a1e2e2a1b1e2e2a1ece2e2a1d2e2e2a1a6edc9e2a1d7a1'
    'e2e3a1d7a1b1d4c1a1d7a1aeb1d4b1a1a1c1a1aea1c0d4b1a1a1b1a1')
C = bytes.fromhex('a1b1d4c1a1a7a1a7d4d1a1afa1e3d192b090c090d090c0d08f')
HEAD = bytes.fromhex('d8b7a1a4') + G
PREFIX = 'ط·' + G.decode(CODECS[29])
QUEUE = bytes.fromhex('aea1c0d4b1a1a1b1a1')


def example(level):
    if level != 'L':
        raise ValueError('This witness is for L')
    return PREFIX + C.decode(CODECS[22]), HEAD + C


def check_prefix():
    """No possible scalar word straddles the last prescribed byte."""
    assert len(PREFIX) == 29 and len(HEAD) == 58 and HEAD[49:] == QUEUE
    for expanded in (False, True):
        for guess in ((0, 3, 26, 20) if expanded else (0, 3, 26)):
            ends = [0]
            for c in PREFIX:
                nxt = []
                for i in ends:
                    for x in words(c, expanded, guess):
                        if x.startswith(HEAD[i:]) or HEAD.startswith(x, i):
                            assert i + len(x) <= 58
                            nxt.append(i + len(x))
                ends = nxt
            expected = [49] if guess == 0 else []
            if expanded and guess in (0, 26):
                expected.append(58)
            assert sorted(ends) == expected

    for expanded in (False, True):
        [(guess, path)] = factors(PREFIX, HEAD[:49], expanded)
        assert not guess and path[0] == (b'\xd8', {(24, 4)})
        assert path[-1] == (b'\xc1\xa1', {(28, 4)})
        assert packing(path, guess, 0)['bits'] == 1011
    base = solve(PREFIX, HEAD[:49], 0, False)
    assert base.bits == 1011 and base.segments[-1] == (28, 4, b'\xc1\xa1')

    declared, implicit = factors(PREFIX, HEAD, True)
    for (g, path), guess, price in ((declared, 0, 460), (implicit, 26, 408)):
        assert g == guess and packing(path, g, 0)['bits'] == price
        if not g:
            assert path[0] == (b'\xd8\xb7', {(26, 4)})
            assert path[-1] == (b'\xb1\xa1', {(29, 4), (29, 13)})
        else:
            assert path[-1] == (b'\xb1\xa1', {(0, 13)})


def copy_bounds():
    """Check the arithmetic for every continuation cheaper than 684 bits."""
    need = capacity(9, 'L') + 1 - 1011 - 8*len(QUEUE)
    assert need == 774
    # Expanded body price per scalar and charge for a base Byte copy.
    # Three is a lower bound even at the cheapest Numeric packing phase.
    double_or_ascii = [(13, 40), (3, 8)] + [(8*n, 24 + 8*n) for n in (2, 3, 4)]
    assert all(13*z <= 40*p for p, z in double_or_ascii)
    assert 40*(683-408-2*12) < 13*need   # at most one implicit mode change
    assert 40*(683-460) < 13*need        # declared case needs a singleton
    room = 683 - 460 - 24
    assert room == 199 and 4*(room-12) < need
    assert 4*room - 24 < need
    assert all(4*p-z >= 24 for p, z in [(8, 8), *double_or_ascii[2:]])
    assert [(h, m) for h in range(room//13+1) for m in range(room//8+1)
            if 13*h+8*m <= room and 40*h+32*m >= need] == [(1, 23)]
    # The lone extra native must continue ECI 29 before the new Byte page.
    first = [(c, x, e) for c in HANZI for e, x in units(c).items()
             if QUEUE.startswith(x)]
    assert first == [('恣', b'\xae\xa1', 28)]
    assert 40 + 32*23 - 24 < need


def implicit():
    """Hanzi, then optional Kanji. No alignment within the cell budget."""
    # Reversible Shift JIS pairs and the implicit Hanzi table lie in the BMP.
    moves = defaultdict(set)
    for code in range(65536):
        c = chr(code)
        if not clean(c):
            continue
        u = units(c)
        for mode, y in ((13, PLAIN.get(c)), (8, u.get(20))):
            if y and len(y) == 2:
                for x in set(u.values()):
                    assert 1 <= len(x) <= 3
                    moves[mode, x[0]].add((x, y))
    limit = (683 - 408)//13
    assert limit == 21
    states = {(QUEUE, 13)}
    counts = []
    for i in range(1, limit+1):
        nxt = set()
        for q, previous in states:
            for mode in ((13, 8) if previous == 13 else (8,)):
                for x, y in moves[mode, q[0]]:
                    if (q+y).startswith(x):
                        rest = (q+y)[len(x):]
                        assert rest
                        if len(rest) <= limit-i:
                            nxt.add((rest, mode))
        counts.append(len(nxt))
        states = nxt
        if not states:
            break
    assert counts == [2, 5, 23, 110, 532, 2149, 6145, 8409, 7110, 4284, 1090, 71, 0]
    print('Implicit queue sizes', counts, flush=True)


def verify():
    check_prefix()
    copy_bounds()
    implicit()
    text, raw = example('L')
    assert (len(text), len(raw)) == (54, 83)
    assert [capacity(v, 'L') for v in (4, 5, 9, 10)] == [640, 864, 1856, 2192]
    [(guess, path)] = factors(text, raw, False)
    assert not guess and b''.join(x for x, _ in path[:29]) == HEAD[:49]
    for expanded, prices in ((False, (1857, 2189)), (True, (684, 704, 708))):
        assert tuple(p['bits'] for p in proofs(text, raw, expanded))[:len(prices)] == prices
        for band, price in enumerate(prices):
            p = solve(text, raw, band, expanded)
            assert p.bits == price == len(stream((9, 10, 27)[band], p.segments))
            if expanded:
                assert floor(text, raw, band) == price
                continue
            assert len(p.segments) == 50
            assert all(e != prev for (e, _, _), prev in
                       zip(p.segments, [0] + [e for e, _, _ in p.segments]))
            assert [len(x) for _, m, x in p.segments if m == 8] == [2]
            h = sorted(len(x)//2 for _, m, x in p.segments if m == 13)
            assert h == [1]*(10*band) + [2, 2]

    v, base, original = certify(text, raw, 'L', False)
    w, expanded, reduced = certify(text, raw, 'L', True)
    assert (v, w, base.bits, expanded.bits) == (10, 5, 2189, 684)
    assert expanded.segments == ((26, 4, HEAD[:2]), (30, 13, HEAD[2:4]),
                                 (29, 13, G), (22, 4, C))
    out = Path('out/684_L')
    out.mkdir(parents=True, exist_ok=True)
    (out/'base.png').write_bytes(original)
    (out/'expanded.png').write_bytes(reduced)
    print('X Z Y 1857 2189 684, versions 10-L and 5-L, both readers passed', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
