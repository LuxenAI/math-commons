"""Sharp version 10-M price for a 16-scalar prefix. See 554_M.md."""
from collections import defaultdict
from functools import cache
from itertools import product
from pathlib import Path

from cuts import factors, packing, proofs, words
from emit import stream
from mappings import HANZI, PLAIN, clean, units
from near_miss import catalogue, maximum
from optimize import capacity, certify, solve
from pair_l import PAGES
from projection import floor
from v10_further import example


TEXT, RAW = example('M')
PREFIX, HEAD = TEXT[:16], RAW[:32]
QUEUE = bytes.fromhex('a1eca1c0bcf6')


def prefix():
    """Match unknown continuations and price each surviving prefix."""
    assert PREFIX == 'ط·”ぁ惜”惜”±惜§±洇§±荐' and HEAD[26:] == QUEUE
    for expanded in (False, True):
        for g in ((0, 3, 26, 20) if expanded else (0, 3, 26)):
            ends = [0]
            for c in PREFIX:
                nxt = []
                for i in ends:
                    for x in words(c, expanded, g):
                        if HEAD.startswith(x, i) or x.startswith(HEAD[i:]):
                            assert i + len(x) <= len(HEAD)
                            nxt.append(i + len(x))
                ends = nxt
            expected = [26] if not g else []
            if expanded and g in (0, 26):
                expected.append(32)
            assert sorted(ends) == expected

        [(guess, path)] = factors(PREFIX, HEAD[:26], expanded)
        assert not guess and path[0] == (b'\xd8', {(24, 4)})
        assert path[-1] == (b'\xe4\xa6', {(20, 4), (20, 8)})
        for band, price in enumerate((515, 587)):
            assert packing(path, guess, band)['bits'] == price
            p = solve(PREFIX, HEAD[:26], band, expanded)
            assert p.bits == price and p.segments[-1] == (20, 8, b'\xe4\xa6')

    explicit, implicit = factors(PREFIX, HEAD, True)
    assert explicit[0] == 0 and implicit[0] == 26
    assert explicit[1][0] == (b'\xd8\xb7', {(26, 4)})
    assert explicit[1][-1] == (b'\xbc\xf6', {(29, 4), (29, 13)})
    assert implicit[1][-1] == (b'\xbc\xf6', {(0, 13)})
    assert packing(implicit[1], 26, 0)['bits'] == 239

    # Directly enumerate full assignment/mode strings for the 32-byte path.
    assert all(len(x) == 2 for x, _ in explicit[1])
    end = {}
    for labels in product(*(row for x, row in explicit[1])):
        cost = 0
        old = (0, 0)
        for label in labels:
            e, m = label
            assert e and m in (4, 13)
            cost += 12*(e != old[0]) + (12 if m == 4 else 16)*(label != old)
            cost += 16 if m == 4 else 13
            old = label
        end[old] = min(end.get(old, 10**6), cost)
    assert end == {(29, 13): 291, (29, 4): 306}


def profiles():
    """Return extra Hanzi, non-ASCII Byte scalars, bytes in final Byte run."""
    need = capacity(9, 'M') + 1 - 515 - 8*len(QUEUE)
    assert need == 894
    assert 40*(553-239-24) < 13*need    # two implicit switches
    assert 40*(553-291) < 13*need       # declared without a high singleton
    assert 4*(553-306-24) < need        # prefix ends in Byte
    room = 553-291-24
    assert room == 238
    assert 4*(room-24) < need           # second assignment change
    assert 4*(room-12)-12 < need        # extra native or Alphanumeric
    assert 4*(room-14)-4 < need         # extra Numeric
    rows = {(h, k, b) for h in range(room//13+1)
            for b in range(1, (room-13*h)//8+1)
            for k in range(1, b+1) if 40*h + 8*b + 24*k >= need}
    assert rows == {(0,28,28), (0,28,29), (0,29,29),
                    (1,27,27), (1,27,28), (1,28,28),
                    (2,26,26), (4,23,23)}
    return rows


def implicit_and_pages():
    """Check native reachability, and enumerate the high singleton assignments."""
    moves = defaultdict(set)
    pages = set()
    halfwidth = 0
    for i in range(65536):
        c = chr(i)
        if not clean(c):
            continue
        u = units(c)
        for mode, y in ((13, PLAIN.get(c)), (8, u.get(20))):
            if not y or len(y) != 2:
                continue
            for x in set(u.values()):
                assert 1 <= len(x) <= 3
                moves[mode, x].add(y)
        if not c.isascii():
            for e, y in u.items():
                if len(y) == 1:
                    pages.add(e)
            if y := u.get(20):
                if len(y) == 1:
                    halfwidth += 1
                    assert 0xa1 <= y[0] <= 0xdf
                    assert set(u.values()) == {y, c.encode()} and c.encode()[:1] == b'\xef'
                else:
                    assert len(y) == 2 and y[0] != 0xef
                    assert all(len(x) <= 3 for x in u.values())
    assert pages == set(PAGES) | {20} and halfwidth == 63

    states = {(QUEUE, 13)}
    counts = []
    for i in range(1, 314//13+1):
        nxt = set()
        for q, prev in states:
            # A contraction that needs bytes from its own output would
            # require a queue shorter than the longest possible base word.
            assert len(q) >= 3
            for m in ((13, 8) if prev == 13 else (8,)):
                for n in (1, 2, 3):
                    for y in moves.get((m, q[:n]), ()):
                        rest = q[n:]+y
                        assert rest
                        if 13*(i+len(rest)) + 12*(m == 8) <= 314:
                            nxt.add((rest, m))
        states = nxt
        counts.append(len(nxt))
        if not states:
            break
    assert counts == [10,45,173,504,1466,3739,7724,12982,22308,38601,
                      66944,69745,75928,41413,16262,3767,449,3,0]
    print('Implicit native frontier peaks at', max(counts), 'and ends at', len(counts))


def continuations():
    """Enumerate possible base words opposite zero through four more Hanzi."""
    choices = defaultdict(list)
    for c, y in HANZI.items():
        u = units(c)
        for x in set(u.values()):
            pages = frozenset(e for e in u if u[e] == x)
            gain = 5*int(HANZI[c] == x) + 9*int(u.get(20) == x)
            assert len(x) <= 3 and gain <= 9
            choices[x[0]].append((x, y, pages, gain))
    rows = [[(QUEUE, (), 0)]]
    for _ in range(4):
        nxt = []
        for q, assigned, gain in rows[-1]:
            assert len(q) >= 3
            for x, y, pages, credit in choices[q[0]]:
                if q.startswith(x):
                    nxt.append((q[len(x):]+y, assigned+(pages,), gain+credit))
        rows.append(nxt)
    assert list(map(len, rows)) == [1, 5, 11, 20, 28]
    for row in rows:
        for q, assigned, _ in row:
            assert min(q) >= 128 and len(q) - 2*q.count(0xef) > 3
            if assigned:
                assert 20 not in assigned[0]
    return rows


def declared(shapes):
    rows = continuations()
    pages = {e: catalogue(e) for e in PAGES}
    for x, y in pages[22]:
        if QUEUE.startswith(x):
            assert units(y.decode('cp1251')).get(20) != x

    @cache
    def saving(q):
        """An upper bound, even if the two separate maxima conflict."""
        survivors = {e: maximum(r, 0, q) for e, r in pages.items()}
        possible = {e for e in survivors if survivors[e] >= 0}
        assert possible <= {22}
        if possible:
            return 5*survivors[22] + 9*maximum(pages[22], 1, q)

    summary = []
    for h in (0, 1, 2, 4):
        survivors = []
        for q, assigned, gain in rows[h]:
            c = saving(q)
            if c is None:
                continue
            if h == 4:
                # Any one pair of common assignments can save an opening.
                assert any(a & b for a, b in zip(assigned, assigned[1:]))
                assert 515 + 8*(6+2*h+23) + 24*(h+23-1) < 1457
            survivors.append(gain+c)
        if h == 4:
            summary.append((h, len(survivors), None, None))
            continue
        required = []
        for n, k, b in shapes:
            if n != h:
                continue
            base_bytes = 6 + 2*h + b
            changes = (1457 - 515 - 8*base_bytes + 23)//24
            assert changes <= h+k
            minimum = 587 + 8*base_bytes + 32*changes - 1728
            assert minimum > max(survivors)
            required.append(minimum)
        summary.append((h, len(survivors), min(required), max(survivors)))
    assert summary == [(0,1,27,10), (1,3,35,15), (2,9,43,20), (4,15,None,None)]
    print('Extra Hanzi, possible prefixes, required and available savings', summary)


def verify():
    assert [capacity(v, 'M') for v in (4, 5, 9, 10)] == [512, 688, 1456, 1728]
    prefix()
    shapes = profiles()
    implicit_and_pages()
    declared(shapes)
    assert (len(TEXT), len(RAW)) == (44, 63)
    [(guess, path)] = factors(TEXT, RAW, False)
    assert not guess and b''.join(x for x, _ in path[:16]) == HEAD[:26]
    for expanded, prices in ((False, (1459, 1727)), (True, (554, 574, 578))):
        assert tuple(p['bits'] for p in proofs(TEXT, RAW, expanded))[:len(prices)] == prices
        for band, price in enumerate(prices):
            p = solve(TEXT, RAW, band, expanded)
            assert p.bits == price == len(stream((9, 10, 27)[band], p.segments))
            if expanded:
                assert floor(TEXT, RAW, band) == price
    v, base, original = certify(TEXT, RAW, 'M', False)
    w, expanded, reduced = certify(TEXT, RAW, 'M', True)
    assert (v, w, base.bits, expanded.bits) == (10, 5, 1727, 554)
    assert expanded.segments == ((26, 4, RAW[:2]), (30, 13, RAW[2:4]),
                                 (29, 13, RAW[4:38]), (22, 4, RAW[38:]))
    out = Path('out/554_M')
    out.mkdir(parents=True, exist_ok=True)
    (out/'base.png').write_bytes(original)
    (out/'expanded.png').write_bytes(reduced)
    print('X Z Y 1459 1727 554, versions 10-M and 5-M, both readers passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
