"""Sharp local version 10-L obstruction for a fixed 29-scalar prefix.

Run with the pinned readers and assertions enabled. See NEAR_MISS.md.
"""
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from math import inf
from pathlib import Path

from cuts import factors, proofs, words
from emit import render, stream
from mappings import CODECS, HANZI, clean, decode1, units
from optimize import capacity, certify, solve
from pair_l import PAGES
from projection import floor
from round_price import passes


HANZI_BYTES = bytes.fromhex(
    'a1aea4a1cba1a1a6cba1a1afcba1a1aeeeb9a1a1d1b3b9a1a1c1'
    'b3b9a1b1a1c1d5c2a1b1a1aec1d5c2a1b1a1b0a4d5c2a1eca1b0a1e8')
PREFIX = 'ط·' + HANZI_BYTES.decode('gb2312')
HEAD = bytes.fromhex('d8b7a1a4') + HANZI_BYTES
Q = bytes.fromhex('d5c2a1eca1b0a1e8')
# C22 ending, base narrow X, base middle Z, expanded narrow Y.
CASES = (
    ('e5c2a7a1c0a4e5a7a1d088e5c0a3f5c081f5c086d086b2c2a0', 1856, 2184, 684),
    ('d5c2a7a1c0a4d5a7a1d088d5c0a3e5c081e5d081f5d086b2c2a0', 1864, 2192, 692),
)


def prefix():
    """Exhaust all base word lengths before knowing any continuation."""
    assert len(PREFIX) == 29 and len(HEAD) == 58 and HEAD[50:] == Q
    for guess in (0, 3, 26):
        ends = [0]
        for c in PREFIX:
            new = []
            for i in ends:
                for x in words(c, False, guess):
                    assert i + len(x) <= len(HEAD)
                    if HEAD.startswith(x, i):
                        new.append(i + len(x))
            ends = new
        assert ends == ([50] if not guess else [])

    [(guess, path)] = factors(PREFIX, HEAD[:50], False)
    assert not guess and path[0] == (b'\xd8', {(24, 4)})
    assert path[-2] == (b'\xa1\xb0', {(29, 4), (29, 13)})
    x, labels = path[-1]
    assert x == b'\xa4' and all(m == 4 and e not in (20, 29) for e, m in labels)
    assert [p['bits'] for p in proofs(PREFIX, HEAD[:50], False)][:2] == [1019, 1171]
    for band, cost in enumerate((1019, 1171)):
        plan = solve(PREFIX, HEAD[:50], band, False)
        assert plan.bits == cost and plan.segments[-1] == (3, 4, x)
        for e, m in labels:
            if e:
                variant = plan.segments[:-1] + ((e, m, x),)
                assert len(stream((9, 10)[band], variant)) == cost


def catalogue(page):
    """All high-byte C steps, recording exact native eligibility."""
    rules = {}
    for b in range(128, 256):
        y = bytes([b])
        c = decode1(y, CODECS[page])
        if c is None:
            continue
        u = units(c)
        assert not c.isascii() and ord(c) != 0xfeff and u[page] == y
        for x in set(u.values()):
            if min(x) < 128:
                continue
            h = int(HANZI.get(c) == x)
            k = int(u.get(20) == x)
            assert 1 <= len(x) <= 3 and h + k <= 1
            assert not (h or k) or len(x) == 2
            assert not k or {e for e in u if u[e] == x} == {20}
            if len(x) > 1 and x.endswith(y):
                assert len(x) == 2 and not (h or k)
            rules[x, y] = h, k
    return rules


def maximum(rules, index, queue=Q):
    """Maximum H or K on a freely rotating queue. -1 means unreachable."""
    reductions = defaultdict(list)
    roots = set()
    for (x, y), gains in rules.items():
        reductions[x].append((y[0], gains[index]))
        if len(x) > 1 and x.endswith(y):
            roots.add(x[0])

    @cache
    def inside(w):
        scores = {w[0]: 0} if len(w) == 1 else {}
        for n in (2, 3):
            for cuts in combinations(range(1, len(w)), n-1):
                parts = [inside(w[i:j]) for i, j in zip((0, *cuts), (*cuts, len(w)))]
                for children in product(*parts):
                    for b, gain in reductions.get(bytes(children), ()):
                        score = gain + sum(p[t] for p, t in zip(parts, children))
                        scores[b] = max(scores.get(b, -1), score)
        # One-byte rules have zero gain. Saturate even if there are cycles.
        work = list(scores)
        while work:
            a = work.pop()
            for b, gain in reductions.get(bytes([a]), ()):
                assert not gain
                if scores[a] > scores.get(b, -1):
                    scores[b] = scores[a]
                    work.append(b)
        return scores

    best = max((inside(queue[i:] + queue[:i]).get(root, -1)
                for i in range(len(queue)) for root in roots), default=-1)
    inside.cache_clear()
    return best


def control(rules):
    """Independent bounded reverse passes. Accept the single queue Q at state 2."""
    states = (0, 1, 3, 4, 5, 6, 7, 8, 2)

    def arcs(c, wrap):
        assert not wrap
        for i, b in enumerate(Q):
            if c == b:
                yield states[i], states[i+1]

    def check(limit, budget, allow_k=True):
        moves = [(x, y, len(x)-1-h-k) for (x, y), (h, k) in rules.items()
                 if allow_k or not k]
        return passes(moves, False, limit, budget, edges_for=arcs, states=len(states))

    assert check(27, 4) == check(27, 5, False) == inf
    assert check(22, 5) == inf and check(27, 5) == 23


def prices():
    """Integer consequences of the two prices, including an ASCII allowance."""
    best = {}
    for m in range(1, 28):
        for r in range(m+1):
            upper = 1083 + 8*m + 24*r
            # If there can be four ASCII scalars, even K=0 misses the target.
            if m-r >= 4:
                assert upper < 1856
                best[m] = max(best.get(m, 0), upper)
                continue
            for h in range(3):
                for k in range(2):
                    z = 1235 + 8*m + 32*r - 5*h - 9*k
                    if z <= 2192:
                        x = upper - 3*k
                        best[m] = max(best.get(m, 0), x)
                        if x >= 1856:
                            assert (m, r, h, k, x, z) in (
                                (25, 24, 1, 1, 1856, 2189),
                                (25, 24, 2, 1, 1856, 2184),
                                (26, 24, 2, 1, 1864, 2192))
    assert max(best[m] for m in best if m <= 25) == 1856
    assert best[26] == 1864 and best[27] < 1856


def witness(row, rules):
    tail, x, z, y = row
    tail = bytes.fromhex(tail)
    text, raw = PREFIX + tail.decode(CODECS[22]), HEAD + tail
    m = len(tail)
    [(guess, path)] = factors(text, raw, False)
    assert not guess and len(path) == 29 + m
    q, h, k = Q, 0, 0
    for (word, _), b in zip(path[29:], tail):
        assert q and (q + bytes([b])).startswith(word)
        q = (q + bytes([b]))[len(word):]
        dh, dk = rules[word, bytes([b])]
        h, k = h + dh, k + dk
    assert not q and (h, k) == (2, 1)

    for expanded, costs in ((False, [x, z]), (True, [y, y+20])):
        assert [p['bits'] for p in proofs(text, raw, expanded)][:2] == costs
        for band, cost in enumerate(costs):
            plan = solve(text, raw, band, expanded)
            assert plan.bits == cost == len(stream((9, 10)[band], plan.segments))
    assert floor(text, raw, 0) == y == 484 + 8*m
    v, base, original = certify(text, raw, 'L', False)
    w, expanded, reduced = certify(text, raw, 'L', True)
    assert (v, w, base.bits, expanded.bits) == ((9, 5, x, y) if m == 25 else (10, 5, z, y))
    assert expanded.segments == ((26, 4, HEAD[:2]), (30, 13, HEAD[2:4]),
                                 (29, 13, HANZI_BYTES), (22, 4, tail))
    if v == 9:
        render(text, raw, 'L', 10, solve(text, raw, 1, False).segments)
    out = Path('out/near_miss')
    out.mkdir(parents=True, exist_ok=True)
    (out/f'{m}-base.png').write_bytes(original)
    (out/f'{m}-expanded.png').write_bytes(reduced)
    print('C22', m, 'X Z Y', x, z, y, 'versions L', v, w, flush=True)


def verify():
    assert [capacity(v, 'L') for v in (9, 10)] == [1856, 2192]
    prefix()
    assert len(PAGES) == 19
    for page in PAGES:
        for b in range(128):
            c = chr(b)
            if clean(c):
                assert decode1(bytes([b]), CODECS[page]) == c
                assert set(words(c, False, 0)) == {bytes([b])}
        rules = catalogue(page)
        scores = maximum(rules, 0), maximum(rules, 1)
        assert scores == ((2, 1) if page == 22 else (-1, -1))
    print('All 19 pages checked. Only C22 survives, H <= 2, K <= 1.', flush=True)
    rules = catalogue(22)
    control(rules)
    prices()
    for row in CASES:
        witness(row, rules)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
