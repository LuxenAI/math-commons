"""The first declared incompatibility with single-byte Byte words. See UNIT_FLOOR.md."""
from collections import defaultdict
from itertools import chain
from pathlib import Path
from subprocess import run, check_output
from tempfile import TemporaryDirectory

from cuts import factors
from emit import render, stream
from kanji_cut import segments
from larger import tables as export_rules
from mappings import alphabet, HANZI, SHARED
from onset import catalog
from optimize import certify, solve
from projection import floor


def example(pad):
    text = '　'*pad+'‘źĽĄˇ·”¤§¤Гø'
    words = ['a1a1']*pad+'a1ae bc a5 a1 b7 a1a4 a1b1 a4 a7 a4 c3 b8'.split()
    plans = [(29, 13, 'a1a1'*pad+'a1ae'), (4, 4, 'bca5a1b7'), (30, 13, 'a1a4a1b1'),
             (22, 4, 'a4a7a4c3'), (15, 4, 'b8')]
    return text, bytes.fromhex(''.join(words)), [(a, m, bytes.fromhex(s)) for a, m, s in plans]


def controls():
    dest = Path('out/unit-floor')
    dest.mkdir(exist_ok=True, parents=True)
    for pad in (0, 1):
        text, raw, plan = example(pad)
        for band, v in enumerate((1, 10, 27)):
            y = (239, 267, 271)[band]+13*pad
            assert len(stream(v, plan)) == y
            minimum = y-int(not pad and not band)
            for flag, bits in [(False, ((312, 376, 376), (352, 419, 421))[pad][band]),
                               (True, minimum)]:
                covers = list(factors(text, raw, flag))
                assert all(not g for g, _ in covers)
                assert min(segments(c, band) for _, c in covers) == bits
                assert solve(text, raw, band, flag).bits == bits
            assert floor(text, raw, band) == minimum
            if band:
                x = solve(text, raw, band, False)
                for name, parts in [('base', x.segments), ('expanded', plan)]:
                    (dest/f'{pad}-v{v}-Q-{name}.png').write_bytes(render(text, raw, 'Q', v, parts))
                print('Fixed', v, 'Q pad', pad, 'base', x.bits, 'expanded', y, flush=True)
                continue
            for level in 'LMQH':
                u, base, original = certify(text, raw, level, False)
                w, full, reduced = certify(text, raw, level)
                assert full.bits == minimum and w <= u
                (dest/f'{pad}-{level}-base.png').write_bytes(original)
                (dest/f'{pad}-{level}-minimum.png').write_bytes(reduced)
                if not pad:
                    assert full.segments[0] == (29, 4, bytes.fromhex('a1ae'))
                    (dest/f'{pad}-{level}-hanzi.png').write_bytes(render(text, raw, level, w, plan))
                else:
                    assert list(full.segments) == plan
                print('Pad', pad, level, 'base', u, base.bits, 'minimum', w, minimum,
                      'single-byte plan', y, 'both readers passed', flush=True)


def catalogue():
    words = dict(alphabet())
    def allowed(record):
        return record[3] != 4 or len(record[1]) == 1
    for direction in (-1, 1):
        all_rules, _, initial = catalog(words, direction)
        starts = {(q, e) for q, e in initial if allowed(e)}
        if direction == -1:
            assert not starts
    assert { (x.hex(), y.hex(), a, m, mark) for q, (x, y, a, m, mark) in starts } == {
        ('a1', 'a1'+t, a, 13, False) for t in ['a6', 'ae', 'b1']
        for a in (29, 30) if a == 29 or t != 'a6'}
    assert all(HANZI[c] == SHARED[c] for c in '‘”')
    exact, extended = defaultdict(list), defaultdict(list)
    for x, rules in all_rules.items():
        assert x[0] >= 128
        for r in rules:
            if not allowed(r):
                continue
            _, y, a, m, _ = r
            assert a and (a != 30 or m == 13) and 1 <= len(y) <= 2
            exact[x].append(r)
            for j in range(1, len(x)):
                extended[x[:j]].append(r)
    print('Declared rules', sum(map(len, exact.values())), 'starts', len(starts), flush=True)
    return starts, exact, extended


def search(tables, b, adjust, limit):
    starts, exact, extended = tables
    header = {4: 20 if b else 12, 13: 16+2*b, 8: 12+2*b}
    dist = {}
    queue = [[] for _ in range(limit+1)]
    rotated = visits = 0

    def push(q, a, m, hit, first, cost):
        nonlocal rotated
        if cost+8*((len(q)+1)//2) > limit:
            return
        if not hit and cost+13+(0 if a == 30 else 12+header[13])+28+header[4] > limit:
            return
        # Until the first high byte reaches the front, only ASCII can
        # be consumed. Rotate the entire low prefix for free.
        if q[0] < 128:
            i = next((i for i, c in enumerate(q) if c >= 128), None)
            if i is None:
                return
            q = q[i:]+q[:i]
            rotated += 1
        key = q, a, m, hit, first
        if cost < dist.get(key, limit+1):
            dist[key] = cost
            queue[cost].append(key)

    for q, (_, _, a, m, _) in starts:
        push(q, a, m, False, adjust, 25+header[13])
    lowest = limit+1
    for p, bucket in enumerate(queue):
        for key in bucket:
            if dist[key] != p:
                continue
            visits += 1
            q, e, mode, seen, first = key
            edges = chain(extended.get(q, ()), *(exact.get(q[:i], ()) for i in range(1, min(3, len(q))+1)))
            for x, y, a, m, marked in edges:
                t = p+(8 if m == 4 else 13)
                if (a, m) != (e, mode):
                    t += header[m]+12*(a != e)+13*first
                if t > limit:
                    continue
                z = q+y
                if len(x) >= len(z):
                    if (seen or marked) and x.startswith(z):
                        lowest = min(lowest, t)
                elif z.startswith(x):
                    push(z[len(x):], a, m, seen or marked, False, t)
    print('Band', b, 'adjust', adjust, 'states', visits, 'rotations offered', rotated,
          'minimum', lowest, flush=True)
    assert lowest == limit and visits == len(dist)


def any_words():
    # This first-contact example has a two-byte UTF-8 word.
    t = 'ط·”¤§¤Гø'
    raw = bytes.fromhex('d8b7a1a4a1b1a4a7a4c3b8')
    dest = Path('out/unit-floor')
    dest.mkdir(exist_ok=True, parents=True)
    for b, (v, x, y) in enumerate([(3, 232, 182), (10, 280, 208), (27, 280, 210)]):
        strict, expanded = [solve(t, raw, b, flag) for flag in (False, True)]
        assert (strict.bits, expanded.bits) == (x, y)
        assert floor(t, raw, b) == y
        assert expanded.segments[0] == (26, 4, raw[:2])
        for name, plan in [('base', strict), ('expanded', expanded)]:
            (dest/f'any-v{v}-{name}.png').write_bytes(render(t, raw, 'Q', v, plan.segments))
        print('Any byte lengths', v, 'Q base', x, 'expanded', y, 'both readers passed', flush=True)


def compiled():
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        table, exe = d/'rules', d/'check'
        export_rules(table)
        run(['g++', '-O3', '-Wall', '-Wextra', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
             'cut_price.cpp', '-o', exe], check=True)
        cases = [('unit-relaxed', 239), ('unit-0', 252), ('unit-1', 267), ('unit-2', 271),
                 ('any-0', 182), ('any-1', 208), ('any-2', 210)]
        for arg, y in cases:
            with table.open() as f:
                lines = check_output([exe, arg], stdin=f, text=True).splitlines()
            assert len(lines) == 2
            for reverse, line in enumerate(lines):
                tag, rev, last, single, visits, states, price = line.split()
                assert (tag, rev, last, single) == ('result', str(reverse), '0', '0')
                assert 0 <= int(visits) <= int(states) and int(price) == y+reverse
                assert (int(visits) == 0) == bool(reverse and arg.startswith('unit-'))
                print(arg, line, flush=True)


def verify():
    controls()
    data = catalogue()
    for args in ((0, False, 239), (0, True, 252), (1, False, 267), (2, False, 271)):
        search(data, *args)
    any_words()
    compiled()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
