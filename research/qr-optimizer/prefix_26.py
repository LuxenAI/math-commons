"""Sharp 681-bit and 684-bit bounds after fixing 26 characters. See PREFIX_26.md."""
from collections import Counter, defaultdict
from math import inf

from cuts import factors, packing, words
from mappings import HANZI, PLAIN, alphabet, units
from near_miss import PAGES, catalogue
from optimize import capacity, solve
from pair_l import checked_distances
from round_price import passes
from shift_exit import backward
import v10_681
import v10_684


def prefix(text, raw, cut, base):
    assert len(text) in (24, 25, 26) and len(raw) == 2*len(text)
    offset = 13*(len(text)-26)
    for expanded in (False, True):
        for guess in ((0, 3, 26, 20) if expanded else (0, 3, 26)):
            ends = [0]
            for c in text:
                new = []
                for i in ends:
                    for x in words(c, expanded, guess):
                        if raw.startswith(x, i) or x.startswith(raw[i:]):
                            assert i + len(x) <= len(raw)
                            new.append(i + len(x))
                ends = new
            expected = [cut] if not guess else []
            if expanded and guess in (0, 26):
                expected.append(len(raw))
            assert sorted(ends) == expected
        [(g, path)] = factors(text, raw[:cut], expanded)
        assert not g and path[0] == (b'\xd8', {(24, 4)})
        assert packing(path, 0, 0)['bits'] == base
    plan = solve(text, raw[:cut], 0, False)
    assert plan.bits == base and plan.segments[-1][1] == 4
    (g, dec), (u, imp) = factors(text, raw, True)
    assert g == 0 and u == 26
    assert dec[0][1] == {(26, 4)} and imp[-1][1] == {(0, 13)}
    assert packing(imp, u, 0)['bits'] == 369+offset
    # Keep the active mode at the cut. Permit extending it for free.
    row = {(0, 0): 0}
    for x, labels in dec:
        row = {(p, m): min(v + 12*(p != e) + (16 if m == 13 else 12)*((p, m) != (e, n))
                           + (8*len(x) if m == 4 else 13) for (e, n), v in row.items())
               for p, m in labels if p}
    assert row == {(29, 4): 436+offset, (29, 13): 421+offset}
    print('Base', base, 'declared', row, 'implicit', 369+offset, flush=True)


def native_alignment(start, ceiling, need, implicit=369):
    h = {(x, y, 0) for c, y in PLAIN.items() for x in units(c).values()}
    k = {(x, y, 0) for c, xs in alphabet()
         if len(y := units(c).get(20, b'')) == 2 for x in xs}
    assert all(len(y) == 2 and len(x) <= 3 for x, y, _ in h | k)
    assert {x[:-2] for x, y, _ in h if len(x) > 2 and x.endswith(y)} == {b'\xe4'}
    assert not any(len(x) > 2 and x.endswith(y) for x, y, _ in k)
    assert 40*(ceiling-implicit-36) < 13*need

    # Inverse of H* K* H+. Free rotations are included by backward().
    undo = backward(h), backward(k)
    todo = [(b'\xe4', 0)]
    seen = set()
    while todo:
        q, phase = todo.pop()
        if (q, phase) in seen:
            continue
        seen.add((q, phase))
        for i in range(phase, min(2, phase+1)+1):
            for r, _ in undo[i % 2](q):
                todo.append((r, i))
    assert len(seen) == 20 and max(len(q) for q, _ in seen) == 3
    assert {q for q, i in seen if i == 0} == {b'\xe4', b'\xd1'}
    assert all(q != start for q, _ in seen)
    print('Implicit inverse closure', len(seen), 'states, maximum length 3', flush=True)


def shift_jis(start, ceiling, room, need):
    variants = Counter()
    for c, xs in alphabet():
        if c.isascii():
            continue
        for p, y in units(c).items():
            if p in (20, 29):
                assert len(y) <= 2 and (p == 20 or min(y) >= 128)
            if len(y) == 1 and p not in PAGES:
                assert p == 20
                variants.update((len(x), x == y) for x in xs)
    assert variants == {(1, True): 63, (3, False): 63}
    assert 40*(room+24) < 13*need and 8*((room-24)//2) < need

    values = []
    for h in range(room//13+1):
        for w in range((room-13*h)//16+1):
            for s in range(1, (room-13*h-16*w)//8+1):
                extra = room-13*h-16*w-8*s
                for a in range(extra//3+1):
                    if min(8*a, 12+3*a) > extra:
                        continue
                    score = 40*(h+w)+32*s+8*a
                    if score < need:
                        continue
                    changed = (len(start)+h+w)//2
                    joins = max(0, s-2*changed-w-1)
                    values.append(score-24*joins)
    assert max(values) < need
    assert (len(values), max(values)) == {(683, 238): (33, 760), (680, 235): (20, 680),
                                         (680, 248): (39, 768), (680, 261): (60, 808)}[ceiling, room]
    print('Shift JIS profiles', len(values), 'maximum remaining charge', max(values))


def entrances(start, room, need):
    """Generate positive queues before C, relaxing extra Byte positions."""
    by = defaultdict(set)
    for c, xs in alphabet():
        if c.isascii():
            continue
        for y, g in ((HANZI.get(c), 0), (units(c).get(29), 1)):
            if y:
                assert len(y) == 2 and min(y) >= 128
                for x in xs:
                    assert 1 <= len(x) <= 3
                    by[x[0]].add((x, y, g))
    # Each native costs 12, each Byte pair 24 and the first Byte opening 48.
    assert 4*room-need <= 97
    assert 3*24 + 4*12 > 97

    def grow(q, h, g, data=b''):
        left = room-13*h-16*g-12*bool(g)
        if left < 8 or 40*(h+g)+4*left < need:
            return
        assert g <= 2 and h+g <= 8 and len(q) >= 2
        yield q, left, h, g, data
        for x, y, byte in sorted(by[q[0]]):
            if (q+y).startswith(x):
                yield from grow((q+y)[len(x):], h+1-byte, g+byte, data+y)

    return list(grow(start, 0, 0))


def exact(queue, limit, rules, budget=None):
    # The automaton accepts exactly the given ordered queue. State 2 accepts.
    states = [0, 1, *range(3, len(queue)+1), 2]
    assert len(states) == len(set(states)) == len(queue)+1

    def arcs(c, wrap):
        assert not wrap
        for i, b in enumerate(queue):
            if c == b:
                yield states[i], states[i+1]

    return passes(rules, False, limit, budget, edges_for=arcs, states=len(states))


def finish(start, room, need, ceiling):
    candidates = entrances(start, room, need)
    lengths = Counter(h+g for q, left, h, g, data in candidates)
    expected = ({0: 1, 1: 5, 2: 22, 3: 14, 4: 35, 5: 53, 6: 57, 7: 191}
                if ceiling == 683 else {0: 1, 1: 11, 2: 9, 3: 29, 4: 55, 5: 179, 6: 370})
    assert lengths == expected, lengths
    print('Incoming paths by length', dict(sorted(lengths.items())), flush=True)
    tried, contacts = Counter(), []
    for p in PAGES:
        rules = [(x, y, 1) for x, y in catalogue(p)]
        _, pairs = checked_distances([(x, y[0], 1) for x, y, _ in rules])
        if p == 22 and ceiling == 683:
            assert any(q == v10_684.QUEUE and left//8 == 24 for q, left, *_ in candidates)
            assert exact(v10_684.QUEUE, 25, rules) == 25
        for q, left, h, g, data in candidates:
            limit = left//8
            if pairs.get((q[-1], q[0], True), inf) > limit:
                continue
            if any(pairs.get((a, b, False), inf) > limit for a, b in zip(q, q[1:])):
                continue
            tried[p] += 1
            n = exact(q, limit, rules)
            if n != inf:
                contacts.append((p, q, left, h, g, data, n))
    print('Ordered queue tests by page', dict(tried), flush=True)
    if ceiling == 683:
        assert tried == {7: 271, 22: 378, 24: 3} and not contacts
        print('The positive control aligns in 25 words. No contacts through 683.')
        return
    assert tried == {4: 15, 7: 336, 21: 152, 22: 652, 23: 7, 24: 18}
    assert contacts == [(22, v10_681.QUEUE, 183, 4, 0, v10_681.HEAD[52:], 21)]
    # This is precisely the 30-character prefix of the new example.
    # Four ordinary cells determine the extension, including the text.
    assert v10_681.HEAD[52:].decode('gb2312') == v10_681.PREFIX[26:]
    v10_681.prefix()
    # After 21 Byte words the spare 15 bits cannot buy a neutral mode.
    assert 183-8*21 < 18 and 1070+8*10+32*(183//8) == 1854 < capacity(9, 'L')+1
    print('One contact needs 21 words. At most 22 give a base price at most 1854.')


def verify():
    for module, ceiling, cut, base in ((v10_684, 683, 43, 917), (v10_681, 680, 44, 926)):
        text, raw = module.example('L')
        start = raw[cut:52]
        need = capacity(9, 'L')+1-base-8*len(start)
        room = ceiling-421-24
        assert start[0] >= 128 and start[0] != 0xef
        assert (room, need) == ((238, 868) if ceiling == 683 else (235, 867))
        prefix(text[:26], raw[:52], cut, base)
        native_alignment(start, ceiling, need)
        shift_jis(start, ceiling, room, need)
        finish(start, room, need, ceiling)
        print('10-L, fixed first 26 scalars and 52 bytes, minimum', ceiling+1, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
