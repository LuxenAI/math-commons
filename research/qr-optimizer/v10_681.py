"""Sharp 681-bit result for one version 10-L prefix. See 681_L.md."""
from collections import defaultdict
from functools import cache
from math import inf
from pathlib import Path

from cuts import factors, packing, proofs, words
from emit import stream
from mappings import CODECS, HANZI, PLAIN, alphabet, clean, units
from near_miss import catalogue, maximum
from optimize import capacity, certify, solve
from pair_l import PAGES
from projection import floor
from round_price import passes


G = bytes.fromhex(
    'a1aea4a1cba1a1cba1a6a1cba1afa1cba3aaa1cba3aaa1b1cba3a1c1'
    'a1b1dcb9a1aec1a1ecbaa1eda1aeb1a1ecbaa1d3a1aea1c0a1eca1c2')
C = bytes.fromhex('b1a1a1b1a7a1b1a1a7c0c1a1afc0d192c090d090c0d08f')
PREFIX = 'ط·' + G.decode(CODECS[29])
HEAD = bytes.fromhex('d8b7a1a4') + G
QUEUE = bytes.fromhex('a1d3a1aea1c0a1eca1c2')


def example(level):
    if level != 'L':
        raise ValueError('This witness is for L')
    return PREFIX + C.decode(CODECS[22]), HEAD + C


def prefix():
    """Check that even an unknown byte continuation gives no further paths."""
    assert (len(PREFIX), len(HEAD), HEAD[50:]) == (30, 60, QUEUE)
    for expanded in (False, True):
        for g in ((0, 3, 26, 20) if expanded else (0, 3, 26)):
            ends = [0]
            for c in PREFIX:
                nxt = []
                for i in ends:
                    for x in words(c, expanded, g):
                        if x.startswith(HEAD[i:]) or HEAD.startswith(x, i):
                            assert i + len(x) <= len(HEAD)
                            nxt.append(i + len(x))
                ends = nxt
            expected = [50] if not g else []
            if expanded and g in (0, 26):
                expected.append(60)
            assert sorted(ends) == expected

        [(guess, path)] = factors(PREFIX, HEAD[:50], expanded)
        assert not guess and path[0] == (b'\xd8', {(24, 4)})
        assert path[-1] == (b'\xba', {(10, 4)})
        assert packing(path, guess, 0)['bits'] == 1070
    p = solve(PREFIX, HEAD[:50], 0, False)
    assert p.bits == 1070 and p.segments[-1] == (10, 4, b'\xba')
    explicit, implicit = factors(PREFIX, HEAD, True)
    assert explicit[0] == 0 and implicit[0] == 26
    assert explicit[1][0] == (b'\xd8\xb7', {(26, 4)})
    assert explicit[1][-1] == (b'\xa1\xc2', {(29, 4), (29, 13)})
    assert implicit[1][-1] == (b'\xa1\xc2', {(0, 13)})
    for g, path in (explicit, implicit):
        assert packing(path, g, 0)['bits'] == (421 if g else 473)


def arithmetic():
    need = capacity(9, 'L') + 1 - 1070 - 8*len(QUEUE)
    assert need == 707
    # A declared path needs a non-ASCII singleton and only one new opening.
    assert 40*(680-473) < 13*need
    room = 680 - 473 - 24
    assert room == 183 and 4*(room-12) < need
    # Enumerate the remaining body as one native run and one Byte run.
    # b is the number of bytes in non-ASCII Byte words, k their count.
    choices = {(h, k, b, a) for h in range(room//13+1)
               for b in range(1, (room-13*h)//8+1)
               for k in range((b+3)//4, b+1)
               for a in range((room-13*h-8*b)//8+1)
               if 40*h + 8*(a+b) + 24*k >= need}
    assert choices == {(1, 21, 21, 0)}

    # Implicit UTF-8. Count excess bytes beyond a high pair as ASCII.
    body = 680 - 421 - 2*12
    survivors = {(n, a) for n in range(body//13+1)
                 for a in range(3*(body-13*n)//10+1) if 40*n + 8*a >= need}
    assert survivors == {(17, 4), (18, 0)}
    assert 17*13 + (4*10+2)//3 + 25 > 259 and 17*13 + 4*8 + 24 > 259
    assert 18*13 + min(28, 24+3) > 259


def implicit():
    """Only a Hanzi run and a possible Kanji run can reduce this lead."""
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
    limit = (680-421)//13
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
        states = nxt
        counts.append(len(nxt))
        if not states:
            break
    assert counts == [9, 52, 179, 555, 2159, 4696, 2836, 997, 60, 0]


def height_min(q, rules, limit):
    """Fewest C steps at most limit, using balanced passes with identity padding."""
    # Only reachable output letters and input queue letters need identities.
    assert all((bytes([b]), bytes([b])) in rules for b in q)
    unary, pairs = defaultdict(set), defaultdict(set)
    triples = defaultdict(set)
    ends = set()
    for x, y in rules:
        assert (y, y) in rules
        if len(x) > 1 and x.endswith(y):
            assert len(x) == 2
            ends.add(x[0])
        if len(x) == 1:
            unary[x[0]].add(y[0])
        elif len(x) == 2:
            pairs[x[0], x[1]].add(y[0])
        else:
            assert len(x) == 3
            triples[x[0], x[1]].add((x[2], y[0]))

    leads = {a for a, _ in triples}

    @cache
    def inside(w, cut):
        labels = defaultdict(set)

        def add(b, h, d):
            if h+d >= limit:
                return
            row = labels[b]
            if any(i <= h and j <= d for i, j in row):
                return
            labels[b] = {(i, j) for i, j in row if i < h or j < d}
            labels[b].add((h, d))
            for c in unary[b]:
                add(c, h+1, d)

        if len(w) == 1:
            add(w[0], cut-1, 1-cut)
        for i in range(1, len(w)):
            left = inside(w[:i], min(i, cut))
            right = inside(w[i:], max(0, cut-i))
            for a, h, d in left:
                for b, k, e in right:
                    for y in pairs[a, b]:
                        m = max(h, k)
                        add(y, m+1, d+e+m)
            for a, h, d in left:
                if a not in leads:
                    continue
                for j in range(i+1, len(w)):
                    mid = inside(w[i:j], min(j-i, max(0, cut-i)))
                    for b, k, e in mid:
                        for c, y in triples.get((a, b), ()):
                            for letter, t, f in inside(w[j:], max(0, cut-j)):
                                if c == letter:
                                    m = max(h, k, t)
                                    add(y, m+1, d+e+f+2*m)
        return [(b, h, d) for b, row in labels.items() for h, d in row]

    ans = min((h+d+1 for i in range(len(q))
               for c, h, d in inside(q[i:]+q[:i], len(q)-i)
               if c in ends), default=inf)
    inside.cache_clear()
    return ans


def reverse_min(q, rules):
    """Independent bounded reverse passes through a literal queue automaton."""
    states = [0, 1, *range(3, len(q)+1), 2]

    def arcs(c, wrap):
        assert not wrap
        for i, b in enumerate(q):
            if c == b:
                yield states[i], states[i+1]

    moves = [(x, y, len(x)-1-h-k) for (x, y), (h, k) in rules.items()]
    return passes(moves, False, 21, None, edges_for=arcs, states=len(states))


def declared():
    queues = {c: QUEUE[len(x):]+y for c, y in HANZI.items()
              for x in set(units(c).values()) if QUEUE.startswith(x)}
    assert sum(QUEUE.startswith(x) for c in HANZI for x in set(units(c).values())) == 5
    prices = {'ˇ': inf, '‘': 31, '”': 31, '±': 24, '∮': 24}
    assert queues.keys() == prices.keys()
    # A Shift JIS halfwidth singleton either aligns with its
    # own byte or requires EF at the front of the pending queue.
    singles = {units(c)[20]: xs for c, xs in alphabet()
               if not c.isascii() and len(units(c).get(20, b'')) == 1}
    assert len(singles) == 63 and all(0xef not in q for q in queues.values())
    for y, xs in singles.items():
        assert 0xa1 <= y[0] <= 0xdf and y in xs
        assert all(len(x) == 3 and x[0] == 0xef for x in xs if x != y)

    for page in PAGES:
        rules = catalogue(page)
        for q in queues.values():
            assert (maximum(rules, 0, q) >= 0) == (page == 22)

    rules = catalogue(22)
    for c, q in queues.items():
        price = height_min(q, rules, 31)
        assert price == prices[c] and reverse_min(q, rules) == inf
        print(c, q.hex(), 'minimum through 31', price, flush=True)
    assert height_min(QUEUE, rules, 31) == reverse_min(QUEUE, rules) == 21


def verify():
    prefix()
    arithmetic()
    implicit()
    declared()
    text, raw = example('L')
    assert (len(text), len(raw)) == (53, 83)
    assert [capacity(v, 'L') for v in (4, 5, 9, 10)] == [640, 864, 1856, 2192]
    [(guess, path)] = factors(text, raw, False)
    assert not guess and b''.join(x for x, _ in path[:30]) == HEAD[:50]
    for expanded, prices in ((False, (1860, 2188)), (True, (681, 701, 705))):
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
            assert {m for _, m, _ in p.segments} == {4, 13}
            h = sorted(len(x)//2 for _, m, x in p.segments if m == 13)
            assert h == [1]*(12*band) + [2, 2]

    v, base, original = certify(text, raw, 'L', False)
    w, expanded, reduced = certify(text, raw, 'L', True)
    assert (v, w, base.bits, expanded.bits) == (10, 5, 2188, 681)
    assert expanded.segments == ((26, 4, HEAD[:2]), (30, 13, HEAD[2:4]),
                                 (29, 13, G), (22, 4, C))
    out = Path('out/681_L')
    out.mkdir(parents=True, exist_ok=True)
    (out/'base.png').write_bytes(original)
    (out/'expanded.png').write_bytes(reduced)
    print('X Z Y 1860 2188 681, versions 10-L and 5-L, both readers passed', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
