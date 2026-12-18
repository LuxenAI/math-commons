"""Exact extra-byte maxima when the strict version is one larger."""
from csv import DictWriter
from pathlib import Path

from mappings import CODECS
from optimize import band_of, capacity, certify
from period import example, price, strict
from period_joint import narrow


def boundary(v, level):
    b, c = band_of(v), band_of(v+1)
    cap, larger = capacity(v, level), capacity(v+1, level)
    t = next(t for t in range(1, cap) if price(t, b) > cap)-1
    if t == 0:
        return None
    assert price(t, b) <= cap < price(t+1, b)
    if strict(t, c) <= larger:
        return t, *example(t), strict(t, c), price(t, b)
    # The only gap. At 6-H the first two possible expanded prices
    # both force a strict price above the version 7 capacity.
    assert (v, level, t, cap, larger, b, c) == (6, 'H', 28, 480, 528, 0, 0)
    assert price(t, b)+11 == cap+1
    assert price(t, b)+74 > larger
    t -= 1
    return t, *narrow(t), price(t, b)+34, price(t, b)+11


def verify():
    out = Path('out/period-step')
    out.mkdir(exist_ok=True, parents=True)
    rows = []
    for v in range(2, 41):
        for level in 'LMQH':
            w = v-1
            cap = capacity(w, level)
            result = boundary(w, level)
            row = dict(strict_version=v, expanded_version=w, level=level, max_t='',
                       strict_bits='', expanded_bits='', expanded_capacity=cap,
                       modules_saved=(17+4*v)**2-(17+4*w)**2 if result else '')
            rows.append(row)
            if result is None:
                assert cap < price(1, band_of(w))
                continue
            t, text, raw, x, y = result
            u, base, full = certify(text, raw, level, False)
            z, new, small = certify(text, raw, level, True)
            assert (u, z, base.bits, new.bits) == (v, w, x, y)
            assert new.segments[1][:2] == (30, 13) and b'\xa1\xa4' in new.segments[1][2]
            assert sum(len(data)-len(data.decode(CODECS[a]))
                       for a, m, data in new.segments if m == 4) == t
            row.update(max_t=t, strict_bits=x, expanded_bits=y)
            (out/f'{v}-{level}-strict.png').write_bytes(full)
            (out/f'{v}-{level}-expanded.png').write_bytes(small)
            print(f'{v} to {w} {level}, t={t}, {x} to {y} bits, both readers', flush=True)
    assert len(rows) == 156
    with (out/'steps.csv').open('w', newline='') as f:
        writer = DictWriter(f, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    pairs = [row for row in rows if row['max_t']]
    assert len(pairs) == 150
    print('150 attained one-version drops and 6 impossible configurations')
    print('Expanded capacity filled', sum(r['expanded_bits']==r['expanded_capacity'] for r in pairs))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
