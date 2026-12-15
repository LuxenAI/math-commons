"""A sharp 684-bit bound after fixing 26 characters. See PREFIX_26.md."""
from collections import Counter, defaultdict
from math import inf

from cuts import factors, packing, words
from mappings import HANZI, PLAIN, alphabet, units
from near_miss import PAGES, catalogue
from optimize import capacity, solve
from pair_l import checked_distances
from round_price import passes
from shift_exit import backward
from v10_684 import HEAD, PREFIX, QUEUE, example

TEXT, RAW = PREFIX[:26], HEAD[:52]
START = RAW[43:]
NEED = capacity(9, 'L') + 1 - 917 - 8*len(START)
ROOM = 683 - 421 - 24


def prefix():
    assert START.hex() == 'd4b1a1a1c1a1aea1c0'
    assert NEED == 868 and ROOM == 238
    for expanded in (False, True):
        for guess in ((0, 3, 26, 20) if expanded else (0, 3, 26)):
            ends = [0]
            for c in TEXT:
                new = []
                for i in ends:
                    for x in words(c, expanded, guess):
                        if RAW.startswith(x, i) or x.startswith(RAW[i:]):
                            assert i + len(x) <= len(RAW)
                            new.append(i + len(x))
                ends = new
            expected = [43] if not guess else []
            if expanded and guess in (0, 26):
                expected.append(52)
            assert sorted(ends) == expected
        [(g, path)] = factors(TEXT, RAW[:43], expanded)
        assert not g and path[0] == (b'\xd8', {(24, 4)})
        assert packing(path, 0, 0)['bits'] == 917
    plan = solve(TEXT, RAW[:43], 0, False)
    assert plan.bits == 917 and plan.segments[-1][1] == 4
    (g, dec), (u, imp) = factors(TEXT, RAW, True)
    assert g == 0 and u == 26
    assert dec[0][1] == {(26, 4)} and imp[-1][1] == {(0, 13)}
    assert packing(imp, u, 0)['bits'] == 369
    # Keep the active mode at the cut. Permit extending it for free.
    row = {(0, 0): 0}
    for x, labels in dec:
        row = {(p, m): min(v + 12*(p != e) + (16 if m == 13 else 12)*((p, m) != (e, n))
                           + (8*len(x) if m == 4 else 13) for (e, n), v in row.items())
               for p, m in labels if p}
    assert row == {(29, 4): 436, (29, 13): 421}
    print('Base 917, declared', row, 'implicit 369', flush=True)


def native_alignment():
    h = {(x, y, 0) for c, y in PLAIN.items() for x in units(c).values()}
    k = {(x, y, 0) for c, xs in alphabet()
         if len(y := units(c).get(20, b'')) == 2 for x in xs}
    assert all(len(y) == 2 and len(x) <= 3 for x, y, _ in h | k)
    assert {x[:-2] for x, y, _ in h if len(x) > 2 and x.endswith(y)} == {b'\xe4'}
    assert not any(len(x) > 2 and x.endswith(y) for x, y, _ in k)
    assert 40*(683-369-36) < 13*NEED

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
    assert all(q != START for q, _ in seen)
    print('Implicit inverse closure', len(seen), 'states, maximum length 3', flush=True)


def shift_jis():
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
    assert 40*(683-421) < 13*NEED and 4*(ROOM-24) < NEED

    values = []
    for h in range(ROOM//13+1):
        for w in range((ROOM-13*h)//16+1):
            for s in range(1, (ROOM-13*h-16*w)//8+1):
                extra = ROOM-13*h-16*w-8*s
                for a in range(extra//3+1):
                    if min(8*a, 12+3*a) > extra:
                        continue
                    score = 40*(h+w)+32*s+8*a
                    if score < NEED:
                        continue
                    changed = (len(START)+h+w)//2
                    joins = max(0, s-2*changed-w-1)
                    values.append(score-24*joins)
    assert len(values) == 33 and max(values) == 760
    print('Shift JIS profiles', len(values), 'maximum remaining charge', max(values))


def entrances():
    """Generate positive queues before C, allowing the one extra Byte word anywhere."""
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
    # At most seven native cells or one Byte pair plus one native.
    assert 4*ROOM-NEED == 84
    assert 2*24 + 4*12 > 84

    def grow(q, h, g):
        left = ROOM-13*h-16*g-12*bool(g)
        if left < 8 or 40*(h+g)+4*left < NEED:
            return
        assert g <= 1 and h+g <= 7 and len(q) >= 2
        yield q, left//8, h, g
        for x, y, byte in sorted(by[q[0]]):
            if (q+y).startswith(x):
                yield from grow((q+y)[len(x):], h+1-byte, g+byte)

    return list(grow(START, 0, 0))


def exact(queue, limit, rules):
    # The automaton accepts exactly the given ordered queue. State 2 accepts.
    states = [0, 1, *range(3, len(queue)+1), 2]
    assert len(states) == len(set(states)) == len(queue)+1

    def arcs(c, wrap):
        assert not wrap
        for i, b in enumerate(queue):
            if c == b:
                yield states[i], states[i+1]

    return passes(rules, False, limit, None, edges_for=arcs, states=len(states))


def finish():
    candidates = entrances()
    lengths = Counter(h+g for q, b, h, g in candidates)
    assert lengths == {0: 1, 1: 5, 2: 22, 3: 14, 4: 35, 5: 53, 6: 57, 7: 191}, lengths
    print('Incoming paths by length', dict(sorted(lengths.items())), flush=True)
    tried = Counter()
    for p in PAGES:
        rules = [(x, y, 1) for x, y in catalogue(p)]
        _, pairs = checked_distances([(x, y[0], 1) for x, y, _ in rules])
        if p == 22:
            assert (QUEUE, 24, 3, 0) in candidates
            assert exact(QUEUE, 25, rules) == 25
        for q, limit, _, _ in candidates:
            if pairs.get((q[-1], q[0], True), inf) > limit:
                continue
            if any(pairs.get((a, b, False), inf) > limit for a, b in zip(q, q[1:])):
                continue
            tried[p] += 1
            assert exact(q, limit, rules) == inf, (q.hex(), p, limit)
        if tried[p]:
            print('Page', p, 'ordered queue exclusions', tried[p], flush=True)
    assert tried == {7: 271, 22: 378, 24: 3}
    print('At 25 words the positive control aligns. At the lower price all 652 tests fail.')


def verify():
    text, raw = example('L')
    assert text.startswith(TEXT) and raw.startswith(RAW)
    prefix()
    native_alignment()
    shift_jis()
    finish()
    print('Every version 10-L extension of the first 26 scalars and 52 bytes needs >=684 bits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
