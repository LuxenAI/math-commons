"""Join-dependent direct exits without a d cap. See SHORTEST_JOIN.md."""
from collections import defaultdict
from math import inf
from pathlib import Path
from subprocess import run

from cuts import factors, proofs
from emit import render, stream
from fourth_join import joins
from fourth_price import prior
from larger import TMP, tables
from mappings import SHARED, units
from nojoin38 import DOT, inventory, word
from optimize import solve
from pair_l import catalogue
from projection import floor
from round_price import charge
from shortest_exit import LIMIT, PAGES, longer
from shortest_witness import nine
from third_price import entries

A, B, C = map(bytes.fromhex, ('b7a1a7', 'b7b5a7', 'b7a7a7'))
NINE, TEN = map(bytes.fromhex, ('a7a1a4a1b1', 'a7a7a1a4'))


def local(rules):
    """Price each exceptional queue by direct forward matching."""
    _, words = inventory()
    assert {(r.x, r.y, r.d) for r in words} == set(rules)
    assert min(r.x[0] for r in words) >= 128
    by_first = defaultdict(list)
    for r in words:
        by_first[r.x[0]].append(r)

    def finish(q, left, path):
        if not q:
            yield path
            return
        if q[0] < 128:
            # An ASCII rotation copies the front byte and has no mask.
            price = charge(q[0])
            if left >= price:
                yield from finish(q[1:]+q[:1], left-price, path)
        elif left >= 8:
            for r in by_first[q[0]]:
                if (q+r.y).startswith(r.x):
                    yield from finish((q+r.y)[len(r.x):], left-8, path+(r,))

    dot = word('·', b'\xb7', DOT)
    assert SHARED['”'] == bytes.fromhex('a1b1')
    for q in (A, B, C):
        prefix = (dot,)
        if q != C:
            prefix += (word('”', q[1:2], SHARED['”']),)
        entry, cap, count, least = (TEN, 84, 30, 3) if q == C else (NINE, 80, 90, 2)
        r = q
        for w in prefix:
            assert (r+w.y).startswith(w.x)
            r = (r+w.y)[len(w.x):]
        assert r == entry
        tails = list(finish(entry, cap, ()))
        assert len(tails) == count and min(joins(prefix+t) for t in tails) == least
        print('Pre-dot', q.hex(), 'C charge through', cap, 'paths', count,
              'minimum joins', least, flush=True)


def costs(pages):
    """Minimum charge strictly after the dot, apart from the C opening."""
    assert LIMIT == 112
    best = {}
    special = defaultdict(set)
    for p in PAGES:
        for wrap in (False, True):
            options = entries(pages[p], wrap, LIMIT, None)
            assert len(options) == (0 if wrap else {7: 25, 22: 6394}.get(p, 0))
            for q, c in options.items():
                roots, extra = prior(q)
                for x in set(units('·').values()):
                    for z in roots:
                        r = x+z
                        best[r] = min(best.get(r, inf), c+extra)
                        if r in (A, B, C):
                            special[r].add((p, q, x, c, extra))
    assert len(best) == 20754
    assert {c for c, y in SHARED.items() if y == NINE[-2:]} == {'”'}
    for q in (A, B):
        assert special[q] == {(22, NINE, b'\xb7', 72, 13)}
    assert special[C] == {(22, TEN, b'\xb7', 80, 0)}
    print('Prior queues', len(best), 'three exceptional derivations checked', flush=True)
    return best


def verify():
    TMP.mkdir(exist_ok=True)
    path, exe = TMP/'shortest-join-words.txt', TMP/'shortest-join'
    tables(path)
    _, pages = catalogue(path)
    local(pages[22])
    best = costs(pages)
    run(['g++', '-std=c++20', '-O2', '-Wall', '-Wextra', 'direct16.cpp', '-o', exe],
        check=True)
    for band, target, bound, increase in [
            (0, 292, 233, {A: 9, B: 9, C: 5}),
            (2, 321, 234, {A: 2, C: 4})]:
        table = TMP/f'shortest-join-{band}.txt'
        with table.open('w') as out:
            for q, value in sorted(best.items()):
                penalty = value+increase.get(q, 0)+bound+(45 if band else 37)-target
                assert penalty >= 0
                print(q.hex(), penalty, file=out)
        with path.open('rb') as inp:
            run([exe, table, str(bound), str(len(best))], stdin=inp, check=True)
        longer(pages, band, target-1)
        print('Minimum at one join', target, 'band', band, flush=True)


def witness():
    text, raw, plan, _ = nine()
    assert plan[-2][2].endswith(DOT+SHARED['”']) and text[-11:-9] == '·”'
    data = [DOT, SHARED['”']]+[bytes([b]) for b in plan[-1][2]]
    paths = {tuple(word(c, x, y) for c, (x, _), y in
                   zip(text[-11:], row[-11:], data, strict=True))
             for _, row in factors(text, raw, False)}
    tail, = paths
    assert joins(tail) == 2 and sum(r.d for r in tail[2:]) == 5
    q = A
    for i, r in enumerate(tail):
        if i == 2:
            assert q == NINE
        assert q and (q+r.y).startswith(r.x)
        q = (q+r.y)[len(r.x):]
    assert not q
    print('Two joins, five d on C', text, raw.hex())
    out = Path('out/shortest-join')
    out.mkdir(parents=True, exist_ok=True)
    expected = (283, 317, 319)
    assert tuple(row['bits'] for row in proofs(text, raw, True)) == expected
    for band, version in enumerate((4, 10, 27)):
        assert len(stream(version, plan)) == floor(text, raw, band) == expected[band]
        for expanded, name in [(False, 'strict'), (True, 'expanded')]:
            best = solve(text, raw, band, expanded)
            assert len(stream(version, best.segments)) == best.bits
            if expanded:
                assert tuple(plan) == best.segments
            image = render(text, raw, 'L', version, best.segments)
            (out/f'{name}-{version}-L.png').write_bytes(image)
            print('Both readers', version, 'L', name, best.bits, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    witness()
    verify()
