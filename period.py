"""Exact periodic incompatibility bound. See PERIOD.md."""
from heapq import heappop, heappush
from pathlib import Path
from subprocess import run, check_output
from tempfile import TemporaryDirectory

from cuts import factors, words
from emit import stream
from implicit_v2 import _edges, _index
from kanji_cut import segments
from larger import tables
from mappings import alphabet, decode1
from onset import catalog
from optimize import capacity, certify, solve
from search_labels import _table


def price(t, band):
    if t < 1 or band not in range(3):
        raise ValueError
    q, r = divmod(t-1, 3)
    return (182, 208, 210)[band] + 32*q + (0, 16, 24)[r]


def implicit_side(index, cap, utf=0):
    # Reuse only the word index. Use narrow headers even at the wider widths.
    todo = [(0, b'', False, 0)]
    settled, reach = set(), {}
    while todo:
        score, q, hit, last = heappop(todo)
        key = q, hit, last
        if key in settled or score > cap:
            continue
        settled.add(key)
        reach[q] = reach.get(q, False) or hit
        if q and q[0] < 128:
            heappush(todo, (score, q[1:]+q[:1], hit, last))
        if utf:
            assert not hit
            for n in range(2, min(len(q), 4)+1):
                if decode1(q[:n][::utf], 'utf8'):
                    cost = score+32-8*n+36*(last != 4)
                    heappush(todo, (cost, q[n:]+q[:n], False, 4))
        for r, mode, bad, bits in _edges(index, q):
            if not r:
                continue
            fee = (48 if mode == 13 else 36)*(mode != last)
            cost = score+fee+(39 if mode != 4 else 32-bits)
            if cost <= cap:
                heappush(todo, (cost, r, hit or bad, mode))
    return reach, len(settled)


def implicit(old, cap):
    for direction in (1, -1):
        table = _table(old, 26, direction)
        # The exceptional cell cannot align or cross zero.
        assert all(abs(len(p)-len(s)) <= 1 and not p.startswith(s) and not s.startswith(p)
                   for row in table.values() for p, s, _, bad, _ in row if bad)
        _, count = implicit_side(_index(table, False), cap, direction)
        print('Implicit UTF-8', direction, count, 'states')
    for codec, direction in ((3, -1), (20, 1)):
        dead = _index(_table(old, codec, -direction), backward=(codec == 3))
        assert not any(r for r, *_ in _edges(dead, b''))
        table = _table(old, codec, direction)
        a, b = _index(table, False), _index(table, True)
        limit = (cap+48)//2
        left, _ = implicit_side(a, limit)
        right, _ = implicit_side(b, cap+48-limit)
        for q, hit in left.items():
            for r, _, bad, _ in _edges(a, q):
                after = right.get(r[::-1])
                assert after is None or not (hit or bad or after)
        print('Implicit', codec, len(left), len(right), 'queues, no marked join')


def declared(old):
    for direction in (1, -1):
        exact, _, starts = catalog(old, direction)
        assert all(not hit and a and len(y) <= 3 and m in (4, 13, 8)
                   for _, (_, y, a, m, hit) in starts)
        shared = {q for q, (_, _, a, _, _) in starts if a == 30}
        assert shared == ({b'\xae', b'\xb1'} if direction == 1 else set())
        for q in shared:
            assert not any((q+y).startswith(x) for group in exact.values()
                           for x, y, a, _, _ in group if a == 30)
        print('Starts', direction, len(starts), 'shared leads', len(shared))
    with TemporaryDirectory() as path:
        exe, rules = Path(path)/'period', Path(path)/'words.txt'
        tables(rules)
        run(['g++', '-std=c++20', '-O3', '-D_GLIBCXX_ASSERTIONS',
             'period.cpp', '-o', exe], check=True)
        # Index the results by t modulo three, starting with 0.
        for band in range(3):
            target = [3*price(t, band)-32*t for t in (3, 1, 2)]
            limit = max(target)
            best = [limit+1]*3
            with rules.open() as source:
                lines = check_output([exe, str(band), str(limit)], stdin=source, text=True).splitlines()
            expected = [
                'path 0 26.4=d8/d8b7 '+lead+'30.13=a1/a1b1 22.4=a4/a4 22.4=a1b1/a7 '
                '22.4=a4/a4 22.4=a7a4/c3 15.4=c3b8/b8 0'
                for lead in ('30.13=b7/a1a4 ', '26.4=b7/c2b7 30.13=c2b7/a1a4 ')]
            assert len(lines) == 5 and sorted(lines[1:3]) == sorted(expected)
            assert lines[3] == 'calls 94'
            for line in lines[1:4]:
                print(line)
            lines = [lines[0], lines[-1]]
            for rev, line in enumerate(lines):
                tag, d, cap, before, after, *counts = line.split()
                assert (tag, int(d), int(cap)) == ('result', rev, limit) and len(counts) == 3
                best = list(map(min, best, map(int, counts)))
                print('Band', band, 'reverse', d, 'unmarked', before, 'marked', after, 'scores', *counts)
            # Cheapest possible score of all omitted material at each residue.
            lower = [min(best[i]+(0, 16, 8)[(j-i) % 3] for i in range(3)) for j in range(3)]
            assert lower == target
            print('Sharp scores by residue', *lower, flush=True)


def example(t):
    q, r = divmod(t-1, 3)
    prefix = '😀'*q+('', '߿', '☃')[r]
    text = prefix+'ط·”¤§¤Гø'
    data = prefix.encode()+bytes.fromhex('d8b7a1a4a1b1a4a7a4c3b8')
    return text, data


def strict(t, band):
    return ((232, 280, 280)[band]+8*(len(example(t)[1])-11)
            + (24 if not band else 32)*(t > 1))


def verify_short():
    for c in '😀߿☃':
        assert words(c, True, 0) == {c.encode(): {(26, 4)}}
    for t in range(1, 11):
        text, data = example(t)
        for expanded in (False, True):
            rows = list(factors(text, data, expanded))
            assert len(rows) == 1+expanded and not any(g for g, _ in rows)
            for band, v in enumerate((1, 10, 27)):
                score = (price if expanded else strict)(t, band)
                assert min(segments(chain, band) for _, chain in rows) == score
                plan = solve(text, data, band, expanded)
                assert plan.bits == len(stream(v, plan.segments)) == score
                if expanded:
                    assert plan.segments == ((26, 4, data[:-9]), (30, 13, data[-9:-5]),
                                             (22, 4, data[-5:-1]), (15, 4, data[-1:]))
        print('t', t, 'narrow strict', strict(t, 0), 'expanded', *(price(t, b) for b in range(3)))


def symbols():
    dest = Path('out/period')
    dest.mkdir(exist_ok=True, parents=True)
    for level in 'LMQH':
        for band, end in enumerate((9, 26, 40)):
            cap = capacity(end, level)
            t = next(t for t in range(1, cap) if price(t, band) > cap)-1
            assert price(t, band) <= cap < price(t+1, band)
            text, raw = example(t)
            v, full, png = certify(text, raw, level)
            assert v == end and full.bits == price(t, band)
            (dest/f'{v}-{level}-max.png').write_bytes(png)
            print('Maximum', level, end, 't', t, 'bits', full.bits, 'cap', cap, 'next', price(t+1, band))
            if end == 40:
                assert strict(t, 2) > cap and solve(text, raw, 2, False).bits == strict(t, 2)
            else:
                u, plan, original = certify(text, raw, level, False)
                assert u > v and plan.bits == strict(t, band+1)
                (dest/f'{v}-{level}-max-base.png').write_bytes(original)
                print('  strict', u, plan.bits, 'both readers', flush=True)
    for t, level in [(1, 'M'), (2, 'Q'), (3, 'H'), (4, 'L'), (5, 'M'), (6, 'Q')]:
        text, raw = example(t)
        row = []
        for flag, name in enumerate(('base', 'expanded')):
            v, plan, png = certify(text, raw, level, bool(flag))
            assert plan.bits == (price if flag else strict)(t, 0)
            (dest/f't{t}-{level}-{name}.png').write_bytes(png)
            row.extend([v, plan.bits])
        print('Pair', t, level, *row, 'both readers')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    alphabet_words = dict(alphabet())
    implicit(alphabet_words, 614)
    declared(alphabet_words)
    verify_short()
    symbols()
