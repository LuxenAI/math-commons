"""Sharp expanded price for 11 scalars and 22 bytes of the version 10-M input."""
from collections import Counter, defaultdict
from functools import cache
from math import inf

from cuts import factors, packing, words
from mappings import CODECS, HANZI, alphabet, clean, units
from near_miss import PAGES, catalogue
from optimize import capacity, solve
from pair_l import checked_distances
from prefix_26 import exact, native_alignment
from v10_554 import RAW, TEXT


PREFIX, HEAD = TEXT[:11], RAW[:22]
START = HEAD[16:]
CEILING, ROOM, NEED = 553, 303, 1065


def prefix():
    assert PREFIX == 'ط·”ぁ惜”惜”±惜§' and START.hex() == 'a1c0cfa7a1ec'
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
            expected = [16] if not guess else []
            if expanded and guess in (0, 26):
                expected.append(22)
            assert sorted(ends) == expected
        [(g, path)] = factors(PREFIX, HEAD[:16], expanded)
        assert not g and path[0] == (b'\xd8', {(24, 4)})
        assert path[-1] == (b'\xa1\xb1', {(28, 4)})
        assert [packing(path, 0, b)['bits'] for b in (0, 1)] == [344, 401]
    base = solve(PREFIX, HEAD[:16], 0, False)
    assert base.bits == 344 and base.segments[-1][0:2] == (28, 4)
    (g, dec), (u, imp) = factors(PREFIX, HEAD, True)
    assert g == 0 and u == 26 and dec[0][1] == {(26, 4)}
    assert imp[-1][1] == {(0, 13)} and packing(imp, u, 0)['bits'] == 174
    row = {(0, 0): 0}
    for x, labels in dec:
        row = {(p, m): min(v+12*(p != e)+(16 if m == 13 else 12)*((p, m) != (e, n))
                           +(13 if m == 13 else 8*len(x)) for (e, n), v in row.items())
               for p, m in labels if p}
    assert row == {(29, 13): 226, (29, 4): 241}

    assert (capacity(9, 'M'), capacity(10, 'M')) == (1456, 1728)
    assert 344+4*(CEILING-344) < 1457
    assert NEED == 1457-344-8*len(START)
    assert 40*(CEILING-226) < 13*NEED and ROOM == CEILING-226-24
    native_alignment(START, CEILING, NEED, implicit=174)


def inventory():
    for b in range(128):
        if clean(chr(b)):
            assert units(chr(b)) == dict.fromkeys(CODECS, bytes([b]))
    half = Counter()
    for c, xs in alphabet():
        if c.isascii():
            continue
        u = units(c)
        if len(x := u.get(20, b'')) == 2:
            assert {p for p, w in u.items() if w == x} == {20}
        for p, y in u.items():
            if p in (20, 29):
                assert len(y) <= 2 and (p != 29 or min(y) >= 128)
            if len(y) != 1:
                continue
            if p not in PAGES:
                assert p == 20
                half.update((len(x), x == y) for x in xs)
            for x in xs:
                if len(x) == 2 and x.endswith(y):
                    assert x != HANZI.get(c) and x != u.get(20)
    assert half == {(1, True): 63, (3, False): 63}


def shift_jis(start=START, room=ROOM, floor=NEED, expected=(290, 1008)):
    corrected = []
    for h in range(room//13+1):
        for w in range((room-13*h)//16+1):
            for s in range(1, (room-13*h-16*w)//8+1):
                left = room-13*h-16*w-8*s
                for a in range(left//3+1):
                    if min(8*a, 12+3*a) > left:
                        continue
                    price = 40*(h+w)+32*s+8*a
                    if price < floor:
                        continue
                    changed = (len(start)+h+w)//2
                    interruptions = w + (h if left >= 24 else 0)
                    joins = max(0, s-2*changed-interruptions-1)
                    corrected.append(price-24*joins)
    assert (len(corrected), max(corrected)) == expected and max(corrected) < floor


def widths(k, u, left, floor=NEED, middle=401, lead=6):
    """Yield ASCII count, equal neighbors, Kanji cap and required native saving."""
    for a in range(left//3+1):
        digits = (10*a+2)//3
        if min(8*a, 12+digits) > left:
            continue
        extra = 32*k+8*(u+a)-floor
        for j in range(min(k, extra//24)+1):
            kmax = 2*j+2*a+(extra-24*j)//3
            need = middle+8*(lead+k+u)+32*(k-j)+min(8*a, 15+digits)-1728
            cells = lead+u-1
            if need <= min(9*cells, 5*cells+4*kmax):
                yield a, j, kmax, need


def multiple_changes():
    body = ROOM-24
    assert body == 279
    for k in range(1, body//8+1):
        for u in range((body-8*k)//5+1):
            assert not list(widths(k, u, body-8*k-5*u))


@cache
def profiles(n, left, floor=NEED, middle=401):
    return [(m, a, j, kmax, need)
            for m in range(1, left//8+1)
            for a, j, kmax, need in widths(n+m, n, left-8*m, floor, middle)]


def entrances(start=START, room=ROOM, floor=NEED, initial=28):
    by = defaultdict(set)
    for c, xs in alphabet():
        if c.isascii():
            continue
        for y, byte in ((HANZI.get(c), 0), (units(c).get(29), 1)):
            if not y:
                continue
            assert min(y) >= 128 and len(y) == 2
            for x in xs:
                assert 1 <= len(x) <= 3
                pages = frozenset(p for p, w in units(c).items() if w == x)
                by[x].add((y, byte, pages, HANZI.get(c) == x,
                           len(x) == 2 and units(c).get(20) == x))

    def grow(q, h, g, mask, joins, H, K):
        left = room-13*h-16*g-12*bool(g)
        if left < 8 or 40*(h+g)+4*left < floor:
            return
        # Every retained queue covers every possible next base word.
        assert len(q) >= 6
        yield q, h+g, left, joins, H, K
        for size in (1, 2, 3):
            for y, byte, pages, hz, kj in by[q[:size]]:
                common = mask & pages
                yield from grow(q[size:]+y, h+1-byte, g+byte, common or pages,
                                joins+bool(common), H+hz, K+kj)
    yield from grow(start, 0, 0, {initial}, 0, 0, 0)


def queues():
    counts = Counter()
    kept = defaultdict(set)
    for q, n, left, joins, H, K in entrances():
        counts[n] += 1
        for m, a, j, kmax, need in profiles(n, left):
            if j < joins or kmax < K:
                continue
            req = need-5*H-9*K
            if req <= min(9*(len(q)-1), 5*(len(q)-1)+4*(kmax-K)):
                kept[q].add((m, req, n, a, left))
    assert [counts[i] for i in range(13)] == [
        1, 9, 42, 286, 2366, 10830, 12025, 5225, 595, 1074, 1870, 4074, 7491]
    assert sum(counts.values()) == 45888 and len(kept) == 1112
    return kept


def exclusions(kept):
    tried, reached, rows = Counter(), Counter(), []
    for p in PAGES:
        rules = catalogue(p)
        unit = [(x, y, 1) for x, y in rules]
        _, pairs = checked_distances([(x, y[0], 1) for x, y in rules])
        charge = [(x, y, 9*(len(x)-1)-5*h-9*k) for (x, y), (h, k) in rules.items()]
        assert min(d for _, _, d in charge) >= 0
        for q, candidates in kept.items():
            limit = max(m for m, *_ in candidates)
            if pairs.get((q[-1], q[0], True), inf) > limit:
                continue
            if any(pairs.get((x, y, False), inf) > limit for x, y in zip(q, q[1:])):
                continue
            tried[p] += 1
            first = exact(q, limit, unit)
            if first == inf:
                continue
            reached[p] += 1
            for m, req, n, a, left in sorted(candidates):
                if m < first or exact(q, m, charge, 9*len(q)-req) == inf:
                    continue
                rows.append((p, q.hex(), m, n, a, 40*n+left+24*m+24))
    print('Tried', tried, 'reached', reached, 'rows', len(rows), flush=True)
    assert tried == {4: 26, 7: 965, 21: 34, 22: 1112}
    assert reached == {22: 64} and len(rows) == 8
    assert Counter(r[-1] for r in rows) == {1047: 2, 1050: 4, 1053: 2}
    for p, q, m, n, a, bound in sorted(rows):
        print(p, q, m, n, a, bound)
        assert bound < NEED


def verify():
    prefix()
    inventory()
    multiple_changes()
    shift_jis()
    kept = queues()
    print('11 characters, 22 bytes, 45888 paths and', len(kept), 'queues', flush=True)
    exclusions(kept)
    assert solve(TEXT, RAW, 0, True).bits == CEILING+1
    print('Sharp version 10-M prefix price', CEILING+1)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify()
