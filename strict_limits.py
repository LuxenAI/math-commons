"""Sharp prices for the strict spelling and their 160 joint-fit consequences."""
from csv import DictWriter
from pathlib import Path

from cuts import factors, words
from emit import stream, render
from kanji_cut import segments
from mappings import CODECS
from optimize import band_of, capacity, first, solve
from period import price
from period_joint import narrow
from period_nine import SHORT

WIDE = (('ط·”Ī‘Ρџ', 'd8b7a1a4a1cea1d19f'),
        ('ط·ЁЄЇГСџГ', 'd8b7a1a4a7a7a4a7b3d19fc3'),
        ('ط·ЁぇГССџ', 'd8b7a1a4a7a7a4a7b3c1d19f'),
        ('ط·ЁぇГСџ', 'd8b7a1a4a7a7a4a7b3d19f'))


def least(t, band):
    """Minimum strict bits. The expanded optimum must have a marked Hanzi and t extra Byte bytes."""
    if band not in range(3) or t < 1:
        raise ValueError
    if not band:
        return price(t, 0)+(18 if t <= 2 else 34)
    if t <= 3:
        return (232, 256, 256)[t-1]
    q, r = divmod(t-3, 3)
    return 248+32*q+(0, 16, 24)[r]


def witness(t, band):
    if not band:
        if t > 2:
            return narrow(t)
        _, text, raw = SHORT[t-1]
        return text, bytes.fromhex(raw)
    text, raw = WIDE[min(3, t-1)]
    q, r = divmod(max(t-3, 0), 3)
    prefix = '😀'*q+('', '߿', '☃')[r]
    return prefix+text, prefix.encode()+bytes.fromhex(raw)


def check(t, band, *, factor=False):
    text, raw = witness(t, band)
    x, y = (solve(text, raw, band, flag) for flag in (False, True))
    assert x.bits == least(t, band)
    assert x.bits-y.bits == ((2 if t < 3 else 23) if not band else 7-2*band)
    assert y.segments[1][0:2] == (30, 13) and b'\xa1\xa4' in y.segments[1][2]
    assert t == sum(len(z)-len(z.decode(CODECS[a])) for a, m, z in y.segments if m == 4)
    if factor:
        for flag, plan in ((False, x), (True, y)):
            rows = list(factors(text, raw, flag))
            assert all(not g for g, _ in rows)
            assert plan.bits == min(segments(row, band) for _, row in rows)
            assert all(b''.join(z for z, _ in row) == raw for _, row in rows)
    return text, raw, x, y


def controls():
    for c in '😀߿☃':
        assert words(c, True, 0) == {c.encode(): {(26, 4)}}
    for b in range(3):
        for t in range(1, 20):
            check(t, b, factor=True)
            if t >= (4 if b else 3):
                assert least(t+3, b) == least(t, b)+32
            if t < 8:
                text, raw, x, y = check(t, b)
                print('Control', b, t, text, raw.hex(), x.bits, y.bits)
    print('Matched whole-segment pricing through t = 19 at all three widths', flush=True)


def upper(v, level):
    b = band_of(v)
    cap = capacity(v, level)
    t = 0
    while least(t+1, b) <= cap:
        t += 1
    return t


def boundaries():
    dest = Path('out/strict-limits')
    dest.mkdir(exist_ok=True, parents=True)
    rows, missing, full, drops = [], 0, 0, []
    for v in range(1, 41):
        b = band_of(v)
        for level in 'LMQH':
            t = upper(v, level)
            cap = capacity(v, level)
            exclusion = least(t+1, b)
            assert exclusion > cap
            row = dict(version=v, level=level, capacity=cap, max_t=t or '', strict_bits='',
                       expanded_bits='', next_strict=exclusion, strict_version='', expanded_version='')
            rows.append(row)
            if not t:
                assert cap < least(1, b)
                missing += 1
                continue
            text, raw, x, y = check(t, b)
            assert y.bits < x.bits <= cap
            if x.bits == cap:
                full += 1
            row.update(strict_bits=x.bits, expanded_bits=y.bits)
            for flag, tag, plan in ((False, 'strict', x), (True, 'expanded', y)):
                w, best = first(text, raw, level, flag)
                assert w <= v and (w != v or best == plan)
                row[tag+'_version'] = w
                assert len(stream(v, plan.segments)) == plan.bits
                png = render(text, raw, level, v, plan.segments)
                (dest/f'{v}-{level}-{tag}.png').write_bytes(png)
                if w != v:
                    png = render(text, raw, level, w, best.segments)
                    (dest/f'{v}-{level}-{tag}-min.png').write_bytes(png)
            if row['strict_version'] > row['expanded_version']:
                drops.append((v, level, row['strict_version'], row['expanded_version']))
        print(v, 'L M Q H', *[row['max_t'] or '-' for row in rows[-4:]], flush=True)
    assert len(rows) == 160
    assert missing == 6 and full == 109 and not drops
    with (dest/'limits.csv').open('w', newline='') as f:
        w = DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('No fitting pair', missing, 'verified pairs', len(rows)-missing, 'strict capacity filled', full)
    print('Version reductions at the maxima', len(drops), drops)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    boundaries()
