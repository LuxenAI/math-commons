"""Assemble the fixed-level matrix from the price proofs and verify area ratios."""
import csv
from fractions import Fraction
from pathlib import Path

import bridge
import long_versions
import expanded_prices
import small_versions
import v10_big5
import hanzi_swap
import v10_further
import v10_681
from optimize import capacity, certify
from projection import floor


def ratio(base, expanded):
    return Fraction((17+4*expanded)**2, (17+4*base)**2)


def ten(level):
    # A base symbol requiring v10 must fail at v9. The price at that
    # width is a valid lower bound for every wider expanded width too.
    cap = capacity(9, level)
    if cap >= 968:
        y = 8*((cap+40)//32)+113
    else:
        assert cap == 800
        y = next(p for p, x in enumerate(small_versions.bounds()) if x > cap)
    y = max(y, bridge.lower(level))
    y = max(y, expanded_prices.FLOORS[level])
    return long_versions.least_level_version(y, level), y


def records():
    short = Path('out/short-versions')
    short.mkdir(parents=True, exist_ok=True)
    for level in 'LMQH':
        for b in range(1, 11):
            if b == 1:
                t, raw = '0', b'0'
                v, base, original = certify(t, raw, level, False)
                w, new, reduced = certify(t, raw, level, True)
                x, y = base.bits, new.bits
                assert v == w == 1 and x == y == floor(t, raw, 0) == 18
            elif b == 10:
                w, y = ten(level)
                source = {"L":v10_681,"M":v10_further,"Q":hanzi_swap,"H":v10_big5}[level]
                t, raw = source.example(level)
                v, base, original = certify(t, raw, level, False)
                aw, new, reduced = certify(t, raw, level, True)
                assert v == b and w <= aw == 5
                assert y <= new.bits == floor(t, raw, 0)
                (short/f'{level}{b}-base.png').write_bytes(original)
                (short/f'{level}{b}-expanded.png').write_bytes(reduced)
                yield level, b, w, y, base.bits, aw, new.bits, t, raw.hex()
                continue
            else:
                x, y, w, original, reduced = small_versions.row(level, b)
                t, raw = small_versions.example(y)
            (short/f'{level}{b}-base.png').write_bytes(original)
            (short/f'{level}{b}-expanded.png').write_bytes(reduced)
            yield level, b, w, y, x, w, y, t, raw.hex()
    for level, b, x, w, y, t, h in long_versions.rows():
        yield level, b, w, y, x, w, y, t, h


def check():
    cells = {(l,b): rest for l,b,*rest in records()}
    assert len(cells) == 160
    gaps = set()
    for (level, b), (w, price, x, aw, actual, text, raw) in cells.items():
        assert text and bytes.fromhex(raw)
        assert x <= capacity(b, level)
        assert w == aw == long_versions.least_level_version(price, level)
        assert price <= actual <= capacity(w, level)
        if price < actual:
            gaps.add((level, b))
    assert gaps == {(level, 10) for level in 'LMQ'}
    print(f'All 160 version bounds attained, {len(cells)-len(gaps)} of 160 bit bounds attained')
    with Path('out/versions.csv').open('w', newline='') as stream:
        table = csv.writer(stream)
        table.writerow(['level','base_version','version_floor','price_floor',
                        'example_base_bits','example_version','example_bits','text','hex'])
        for l in 'LMQH':
            for b in range(1, 41):
                table.writerow([l,b,*cells[l,b]])
    for l in 'LMQH':
        best = min(ratio(b, cells[l,b][0]) for b in range(1,41))
        hits = [(b, cells[l,b][0]) for b in range(1,41) if ratio(b,cells[l,b][0]) == best]
        assert all(cells[l,b][3] == w for b,w in hits)
        print(l, hits, best, f'{100*float(1-best):.6f}%')
        assert (best >= Fraction(729,3481) and
                (l != 'L' or hits == [(40,16)] and best == Fraction(729,3481)))
    for b in range(1,41):
        entries = []
        for level in 'LMQH':
            w,y,x,aw,ay,*_ = cells[level,b]
            entries.append(('' if w==aw else '≥')+f'{w} / '+('' if y==ay else '≥')+str(y))
        print('|', b, '|', ' | '.join(entries), '|')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
