"""Equality at the period bound, with a capacity constraint on both spellings."""
from pathlib import Path

from cuts import factors
from kanji_cut import segments
from optimize import capacity, certify, solve
from period import example, price, strict

OUT = Path('out/period-fit')


def second(t):
    assert t % 3 == 2
    text, raw = example(t-1)
    return text.replace('ط', 'ط·'), raw.replace(bytes.fromhex('d8b7'), bytes.fromhex('d8b7c2b7'))


def gap(t, band, duplicate=False):
    fee = 24 if not band else 32
    return (50, 72, 70)[band]+fee*((t > 1)+(duplicate and t > 2))


def paths():
    for duplicate, t in ((False, 1), (True, 2)):
        text, raw = (second if duplicate else example)(t)
        strict_words = ('d8 b7 '+('c2b7 ' if duplicate else '')+'a1 a4 a1b1 a4 a7a4 c3b8').split()
        extra_words = ('d8b7 '+('c2b7 ' if duplicate else '')+'a1a4 a1b1 a4 a7 a4 c3 b8').split()
        for expanded in (False, True):
            rows = list(factors(text, raw, expanded))
            assert len(rows) == 1+expanded and not any(g for g, _ in rows)
            for _, row in rows:
                words = [x.hex() for x, _ in row]
                assert words == strict_words or (expanded and words == extra_words)
                assert row[0][1] == {((24 if words == strict_words else 26), 4)}
                for b in range(3):
                    assert segments(row, b) == price(t, b)+(words == strict_words)*gap(t, b)
        print('Core', text, 'strict words', *strict_words)
    for t in (2, 5, 8, 26):
        for dup in (False, True):
            text, raw = (second if dup else example)(t)
            for b in range(3):
                assert solve(text, raw, b).bits == price(t, b)
                assert solve(text, raw, b, False).bits == price(t, b)+gap(t, b, dup)


def first_version(t, level, duplicate=False, expanded=False):
    for v in range(1, 41):
        b = (v >= 10)+(v >= 27)
        bits = price(t, b)+(0 if expanded else gap(t, b, duplicate))
        if bits <= capacity(v, level):
            return v, bits
    return 41, None


def pair(t, level, duplicate, tag):
    text, raw = (second if duplicate else example)(t)
    result = []
    for expanded, name in ((False, 'base'), (True, 'expanded')):
        expected = first_version(t, level, duplicate, expanded)
        v, plan, png = certify(text, raw, level, expanded)
        assert (v, plan.bits) == expected
        (OUT/f'{tag}-{name}.png').write_bytes(png)
        result.extend([v, plan.bits])
    print(tag, 't', t, 'base, expanded', *result, 'both readers', flush=True)
    return result


def limits():
    for b, v in enumerate((9, 26, 40)):
        for level in 'LMQH':
            cap = capacity(v, level)
            t = next(n for n in range(1, cap) if price(n, b)+gap(n, b) > cap)-1
            assert strict(t, b) <= cap < strict(t+1, b)
            base, x, full, y = pair(t, level, False, f'{v}-{level}')
            assert (base, x, full, y) == (v, strict(t, b), v, price(t, b))
            print('Capacity', cap, 'next strict minimum at equality', strict(t+1, b))
    changes = []
    for t in range(5, 2200, 3):
        for level in 'LMQH':
            a, b = [first_version(t, level, dup)[0] for dup in (False, True)]
            c = first_version(t, level, True, True)[0]
            if c <= 40 and a < b:
                changes.append((b, c, t, level))
    assert len(changes) == 149
    assert [(t, level) for b, c, t, level in changes if b-c > 1] == [(26, 'H')]
    print('Strict version changes', len(changes), 'including', sum(b == 41 for b, *_ in changes), 'overflows')
    assert pair(26, 'H', False, 'single-H') == [7, 528, 6, 454]
    assert pair(26, 'H', True, 'double-H') == [8, 552, 6, 454]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True, parents=True)
    paths()
    limits()
