"""Maximum saving at exactly 19 bits over P. See PERIOD_NINETEEN.md."""
from collections import Counter
from pathlib import Path

from cuts import factors
from kanji_cut import segments
from mappings import CODECS, SINGLE, alphabet, units
from optimize import band_of, certify, solve
from period import price
from period_joint import large_gap
from period_spectrum import recover
from period_strict import contacts, parse, score
from period_tier import OPEN
from projection import floor
from strict_limits import WIDE


def maximum(t, b):
    if b not in range(3) or t < 1:
        raise ValueError
    if t <= 3:
        return (7-2*b if b else 47)+OPEN[b]*(t > 1)
    if t == 4:
        return 220 if b else 164
    if t >= 8 and t%3 == 2:
        return 284 if b else 212
    return 252 if b else 188


def example(t, b):
    if t <= 3:
        s, h = WIDE[0] if b else ('ط·ĦĊ”ŔРЏ', 'd8b7a1a4a1c594c0d08f')
        p = ('', '߿', '☃')[t-1]
        return p+s, p.encode()+bytes.fromhex(h)
    s, raw = large_gap(t)
    return s[:-1]+'В»', raw[:-1]+b'\xc2\xbb'


def proof(b):
    h = OPEN[b]
    paths = Counter()
    reverse = False
    for line in contacts(b, 677 if b else 629).read_text().splitlines():
        if line.startswith('result 1 '):
            reverse = True
        if not line.startswith('path '):
            continue
        points = int(line.split()[1].split('+')[1])
        if points > 57:
            continue
        if reverse:
            assert points == 57 and line.split()[2:4] == ['1', '26.4=bd/bdbdef']
            paths['reverse'] += 1
            continue
        row, k, y, a, m, tail = parse(line, b)
        assert k <= 8 and m == 4
        delta = y-price(k, b)
        assert delta in (0, 3, 8, 11, 16, 19)
        if tail:
            assert a in (13, 16) or (a == 20 and tail == b'\xbd' and delta == 19)
            paths['cross', a] += 1
            continue
        if (19-delta)%8:
            paths['residue'] += 1
            continue
        x = segments(row, b)
        assert row[-1][1] == {(26, 4)}
        assert a in SINGLE or a == 29
        paths['aligned', delta] += 1
        if b and k == 3 and a == 29:
            # At this residue a further two-byte word would spend
            # eight extra bits on top of the 19 already charged.
            assert delta == 19 and score(k, b)+16 > score(k+1, b)
            text, raw = recover(line)
            plan = solve(text, raw, b)
            assert plan.bits == y-(10-2*b)
            assert plan.segments[0][:2] == (26, 4)
            assert plan.segments[-1] == (29, 13, bytes.fromhex('e8e4baa5'))
            paths['native replacement'] += 1
            continue
        # Test each count up to 11, then repeat with three
        # extra bytes. Only the residue can matter beyond k.
        for t in range(k, 12):
            limit = score(t, b)+57
            for prefix in (0, 1):
                for suffix in (0, 1):
                    if prefix and t == k:
                        continue
                    if t > k and not prefix and not (suffix and a == 29):
                        continue
                    if suffix and a == 29 and t == k:
                        continue
                    r = (0, 16, 8)[(t-k)%3]
                    if 3*y-32*k+r+24*(suffix and a != 29) > limit:
                        continue
                    bound = x-y+h*(prefix+suffix)
                    assert bound <= maximum(t, b), (b, t, k, delta, x-y, a, prefix, suffix, bound)
    assert paths == ({
        ('aligned', 3): 1, ('aligned', 11): 43, ('aligned', 19): 246, 'residue': 48,
        ('cross', 13): 380, ('cross', 16): 24, ('cross', 20): 7, 'reverse': 3
    } if not b else {
        ('aligned', 11): 31, ('aligned', 19): 88, 'residue': 38, ('cross', 13): 112,
        'native replacement': 2
    })
    print('Band', b, dict(paths), flush=True)


def examples():
    out = Path('out/period-nineteen')
    out.mkdir(exist_ok=True, parents=True)
    for b in range(3):
        for t in range(1, 18):
            text, raw = example(t, b)
            y = price(t, b)+19
            diff = maximum(t, b)
            for flag in (False, True):
                plan = solve(text, raw, b, flag)
                rows = list(factors(text, raw, flag))
                assert rows and all(not g for g, _ in rows)
                assert min(segments(row, b) for _, row in rows) == plan.bits == y+diff*(not flag)
            assert plan.segments[1][:2] == (30, 13)
            assert sum(len(z)-len(z.decode(CODECS[a])) for a, m, z in plan.segments if m == 4) == t
        print('Band', b, 'attained savings through t=17', [maximum(t, b) for t in range(1, 18)])
    for b, t, level, sizes in (
            (0, 8, 'H', (7, 4)), (0, 5, 'Q', (5, 3)), (1, 68, 'H', (12, 10)),
            (1, 92, 'Q', (12, 10)), (2, 1061, 'L', (28, 27))):
        text, raw = example(t, b)
        y = price(t, b)+19
        if t <= 8:
            assert floor(text, raw, b) == y
        for flag, label in ((False, 'strict'), (True, 'expanded')):
            v, plan, png = certify(text, raw, level, flag)
            assert band_of(v) == b and plan.bits == y+maximum(t, b)*(not flag)
            (out/f'{t}-{level}-{label}.png').write_bytes(png)
            print(t, level, label, 'version', v, 'bits', plan.bits, 'both readers', flush=True)
            if not flag:
                before = v
        assert (before, v) == sizes
        print('Grid saving', f'{100*(1-((17+4*v)/(17+4*before))**2):.4f}%')
        if t <= 8:
            print(text, raw.hex())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert all(len(u) == 1 for c, _ in alphabet() if (u := units(c).get(20, b'')).startswith(b'\xbd'))
    for band in range(3):
        proof(band)
    examples()
