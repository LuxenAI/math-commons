"""A 554-bit lower bound from nine characters of the version 10-M input."""
from collections import Counter, defaultdict
from functools import lru_cache
from math import inf

from cuts import factors, packing, words
from mappings import HANZI, alphabet, units
from near_miss import PAGES, catalogue
from optimize import capacity, solve
from pair_l import checked_distances
from prefix_11 import entrances, inventory, profiles, shift_jis, widths
from prefix_26 import exact, native_alignment
from v10_554 import TEXT, RAW


PREFIX, HEAD = TEXT[:9], RAW[:18]
START = HEAD[12:]
CEILING, ROOM, NEED = 553, 329, 1145


def labels_at_cut(path):
    row = {(0, 0): 0}
    for x, labels in path:
        row = {(p, m): min(v+12*(p != e)+(16 if m == 13 else 12)*((p, m) != (e, n))
                           +(13 if m == 13 else 8*len(x)) for (e, n), v in row.items())
               for p, m in labels if p}
    return row


def short_branch():
    """The expanded 16-byte alternative has its own four-byte lead."""
    [(g, path)] = factors(PREFIX, HEAD[:16], True)
    assert not g and path[0][1] == {(26, 4)}
    labels = labels_at_cut(path)
    assert labels.pop((15, 4)) == 214
    assert len(labels) == 10
    assert all(p in PAGES and m == 4 and v == 238 for (p, m), v in labels.items())
    q = HEAD[12:16]
    assert q.hex() == 'cfa7a1b1'
    unit = [(x, y, 1) for x, y in catalogue(15)]
    assert exact(q, (CEILING-214)//8, unit) == inf
    # A different active page or one further declaration leaves 315 bits.
    body = CEILING-238
    need = 1457-264-8*len(q)
    assert (body, need) == (315, 1161)
    rows = [(k, u, a, j, cap, req) for k in range(1, body//8+1)
            for u in range((body-8*k)//5+1)
            for a, j, cap, req in widths(k, u, body-8*k-5*u, need, 310, len(q))]
    assert rows == [(35, 7, 0, 0, 5, 70)] and 35*8+5*7 == body
    # The only way to buy seven native cells from a single-byte page at
    # this cost is a final Kanji run. With one excess byte it cannot close
    # the lead. Thus the excluded alignment on 15 would be necessary.


def prefix():
    assert PREFIX == 'ط·”ぁ惜”惜”±' and START.hex() == 'cfa7a1b1a1c0'
    for expanded in (False, True):
        for guess in ((0, 3, 26, 20) if expanded else (0, 3, 26)):
            ends = [0]
            for c in PREFIX:
                nxt = []
                for i in ends:
                    for x in words(c, expanded, guess):
                        if HEAD.startswith(x, i) or x.startswith(HEAD[i:]):
                            assert i+len(x) <= len(HEAD)
                            nxt.append(i+len(x))
                ends = nxt
            expected = [12] if not guess else []
            if expanded and not guess:
                expected.append(16)
            if expanded and guess in (0, 26):
                expected.append(18)
            assert sorted(ends) == expected
        [(g, path)] = factors(PREFIX, HEAD[:12], expanded)
        assert not g and path[0] == (b'\xd8', {(24, 4)})
        assert path[-2] == (b'\xa1', {(15, 4)})
        assert path[-1][0] == b'\xb1' and (15, 4) in path[-1][1]
        assert packing(path[:-1], 0, 1)['bits'] == 302
        assert [packing(path, 0, b)['bits'] for b in (0, 1)] == [264, 310]
    base = solve(PREFIX, HEAD[:12], 0, False)
    assert base.bits == 264 and base.segments[-1] == (15, 4, b'\xa1\xb1')
    (g, dec), (u, imp) = factors(PREFIX, HEAD, True)
    assert g == 0 and u == 26 and dec[0][1] == {(26, 4)}
    assert imp[-1][1] == {(0, 13)} and packing(imp, u, 0)['bits'] == 148
    assert labels_at_cut(dec) == {(29, 13): 200, (29, 4): 214}
    assert (capacity(9, 'M'), capacity(10, 'M')) == (1456, 1728)
    assert 264+4*(CEILING-264) < 1457
    assert NEED == 1457-264-8*len(START)
    assert 40*(CEILING-200) < 13*NEED and ROOM == CEILING-200-24
    native_alignment(START, CEILING, NEED, implicit=148)


def equality():
    body = ROOM-24
    assert body == 305
    rows = [(k, u, a, j, cap, need) for k in range(1, body//8+1)
            for u in range((body-8*k)//5+1)
            for a, j, cap, need in widths(k, u, body-8*k-5*u, NEED, 310)]
    assert rows == [(35, 5, 0, 0, 5, 70)]
    assert 8*35+5*5 == body and 32*35+8*5-NEED == 15
    assert [(h, k) for h in range(11) for k in range(6)
            if h+k <= 10 and 5*h+9*k >= 70] == [(5, 5)]


def two_changes():
    """Retain native steps without excess and all possible terminal steps."""
    native, terminal = defaultdict(set), defaultdict(set)
    for c, xs in alphabet():
        if c.isascii():
            continue
        u = units(c)
        for x in xs:
            assert x[0] >= 128
            h = x == HANZI.get(c)
            k = len(x) == 2 and x == u.get(20)
            d = len(x)-1-h-k
            mask = frozenset(p for p, w in u.items() if w == x)
            if not d:
                if y := HANZI.get(c):
                    native[13, x[0]].add((x, y, mask))
                if len(y := u.get(20, b'')) == 2:
                    native[8, x[0]].add((x, y, mask))
            for p, y in u.items():
                if len(y) != 1:
                    continue
                if len(x) == 2 and x.endswith(y):
                    assert p in PAGES and d == 1
                if p in PAGES and (not d or (d == 1 and x.endswith(y))):
                    terminal[p].add((x, y[0], d))

    def advance(states, mode):
        result = set()
        for q, last in states:
            assert len(q) >= 6
            for x, y, mask in native[mode, q[0]]:
                if q.startswith(x) and not last & mask:
                    result.add((q[len(x):]+y, mask))
        return result

    initial = {(START, frozenset([15]))}
    values, pending = [], set()
    for h in range(6):
        states = initial
        for _ in range(5-h):
            states = advance(states, 8)
        values.append((len(initial), len(states)))
        pending.update(q for q, _ in states)
        initial = advance(initial, 13)
    assert values == [(1, 27), (1, 41), (3, 45), (3, 18), (0, 0), (0, 0)]
    assert len(pending) == 125
    for p in PAGES:
        _, pair = checked_distances(terminal[p])
        for q in pending:
            assert (pair.get((q[-1], q[0], True), inf) > 1 or
                    any(pair.get((a, b, False), inf) > 1 for a, b in zip(q, q[1:])))
    print('Two changes, 125 queues excluded on all 19 pages', flush=True)


def candidates():
    counts, kept = Counter(), defaultdict(set)
    for q, n, left, joins, H, K in entrances(START, ROOM, NEED, 15):
        counts[n] += 1
        for m, a, j, cap, need in profiles(n, left, NEED, 310):
            if j < joins or cap < K or 40*n+left+24*m+24 < NEED:
                continue
            req = need-5*H-9*K
            if req <= min(9*(len(q)-1), 5*(len(q)-1)+4*(cap-K)):
                kept[q].add((m, req, n, a, left))
    assert [counts[i] for i in range(15)] == [
        1, 7, 59, 469, 2997, 15736, 73819, 177073, 154912, 56028, 5887,
        11764, 22512, 44749, 87341]
    assert sum(counts.values()) == 653354 and len(kept) == 5102
    assert sum(map(len, kept.values())) == 10636
    print('653354 prefixes, 5102 queues, 10636 price rows', flush=True)
    return kept


def parser(rules, limit, *, target=None):
    """Height, steps minus height, and native saving on one final page."""
    unary, pairs, triples = defaultdict(set), defaultdict(set), defaultdict(set)
    roots = set()
    for (x, y), (h, k) in rules.items():
        if len(x) > 1 and x.endswith(y):
            assert len(x) == 2 and h == k == 0
            roots.add(x[0])
        if len(x) == 1:
            assert h == k == 0
            unary[x[0]].add(y[0])
        elif len(x) == 2:
            pairs[x[0], x[1]].add((y[0], 5*h+9*k))
        else:
            assert len(x) == 3 and h == k == 0
            triples[x[0], x[1]].add((x[2], y[0]))
    if target is not None:
        # Stop at a specified residual instead of a C alignment. As
        # usual the returned step count includes one terminal word.
        roots = {target}
    leads = {a for a, _ in triples}

    @lru_cache(maxsize=150000)
    def inside(w, cut):
        labels = defaultdict(set)

        def add(b, h, d, s):
            if h+d >= limit:
                return
            row = labels[b]
            if any(i <= h and j <= d and k >= s for i, j, k in row):
                return
            labels[b] = {(i, j, k) for i, j, k in row if i < h or j < d or k > s}
            labels[b].add((h, d, s))
            for y in unary[b]:
                add(y, h+1, d, s)

        if len(w) == 1:
            add(w[0], cut-1, 1-cut, 0)
        for i in range(1, len(w)):
            left = inside(w[:i], min(i, cut))
            if not left:
                continue
            right = inside(w[i:], max(0, cut-i))
            for a, h, d, u in left:
                for b, k, e, v in right:
                    for y, g in pairs[a, b]:
                        t = max(h, k)
                        add(y, t+1, d+e+t, u+v+g)
                if a not in leads:
                    continue
                for j in range(i+1, len(w)):
                    mid = inside(w[i:j], min(j-i, max(0, cut-i)))
                    for b, k, e, v in mid:
                        for c, y in triples.get((a, b), ()):
                            for letter, r, f, z in inside(w[j:], max(0, cut-j)):
                                if c == letter:
                                    t = max(h, k, r)
                                    add(y, t+1, d+e+f+2*t, u+v+z)
        return [(b, h, d, s) for b, row in labels.items() for h, d, s in row]

    def query(q):
        return [(h+d+1, s) for i in range(len(q))
                for c, h, d, s in inside(q[i:]+q[:i], len(q)-i) if c in roots]

    return query, inside.cache_clear


def exclusions(kept):
    tried, reached, rows = Counter(), Counter(), []
    for p in PAGES:
        rules = catalogue(p)
        _, pair = checked_distances([(x, y[0], 1) for x, y in rules])
        query, clear = parser(rules, ROOM//8)
        for q, options in sorted(kept.items()):
            limit = max(m for m, *_ in options)
            if pair.get((q[-1], q[0], True), inf) > limit:
                continue
            if any(pair.get((x, y, False), inf) > limit for x, y in zip(q, q[1:])):
                continue
            tried[p] += 1
            scores = query(q)
            if not any(t <= limit for t, s in scores):
                continue
            reached[p] += 1
            for m, req, n, a, left in sorted(options):
                if any(t <= m and s >= req for t, s in scores):
                    rows.append((p, q.hex(), m, n, a, 40*n+left+24*m))
        clear()
    print('Tried', tried, 'reached', reached, 'rows', rows, flush=True)
    assert tried == {4: 164, 7: 4739, 21: 117, 22: 5102, 23: 18, 24: 14}
    assert reached == {22: 333}
    assert rows == [(22, 'a1b1a1c0cfa7', 32, 1, 14, 1124),
                    (22, 'cfa7a1b1a1c0', 33, 0, 15, 1121)]
    assert max(row[-1] for row in rows) < NEED


def control():
    # The actual suffix uses ten more ordinary Hanzi and 25 C words.
    q = bytes.fromhex('f6a1eca1aec0bc')
    assert RAW[31:38] == q
    assert ROOM+1 == 13*10+8*25
    rules = catalogue(22)
    query, clear = parser(rules, 25)
    scores = query(q)
    clear()
    charge = [(x, y, 9*(len(x)-1)-5*h-9*k) for (x, y), (h, k) in rules.items()]
    assert any(t <= 25 and s >= 10 for t, s in scores)
    assert exact(q, 25, charge, 9*len(q)-10) <= 25
    assert solve(TEXT, RAW, 0, True).bits == CEILING+1


def verify():
    prefix()
    inventory()
    short_branch()
    equality()
    two_changes()
    shift_jis(START, ROOM, NEED, (562, 1136))
    exclusions(candidates())
    control()
    print('Sharp version 10-M price with nine prescribed characters', CEILING+1)


if __name__ == '__main__':
    verify()
