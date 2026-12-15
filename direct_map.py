"""Build a self-contained table of sharp direct prices and verified comparisons."""
import base64
import json
from pathlib import Path

import ascii_direct
from cuts import factors
from direct_join import instance
from emit import render, stream
from fourth_join import TEXT, RAW, joins
from fourth_witness import example
from mappings import CODECS
from nojoin38 import DOT, word
from optimize import certify, solve
from shortest_witness import nine


# Each key maps to one fixed text+payload input. A width may change the winner.
CAPS = [0, 1, 2, 3, 5, 6, 7, 43, 44, 45]


def winner(d, k, band):
    if d < 2 or (d == 2 and k < 43):
        return None
    if d == 2:
        return str(min(k, 45))
    if d == 3:
        return 's'+str(min(k, 7))+('b' if 2 <= k <= 4 and band else '')
    if k < 2 or (k == 2 and (d == 4 or band == 1)):
        return 'zero'
    if d >= 5 and (band == 0 or k == 2):
        return 'nine'
    return 'wide' if band == 2 else 'ten'


def inputs():
    for k in (43, 44, 45):
        yield str(k), instance(k)[:2]
    _, paths = ascii_direct.exits(False)
    for k in CAPS[:7]:
        for wide in ([False, True] if k in (2, 3) else [False]):
            opening, s, c = ascii_direct.example(k, paths, wide)
            pieces = [(p, bytes.fromhex(y)) for p, _, y in opening]+[(30, s), (22, c)]
            text = ''.join(y.decode(CODECS.get(p, 'euc_kr')) for p, y in pieces)
            yield winner(3, k, int(wide)), (text, b''.join(y for _, y in pieces))
    yield 'zero', (TEXT, RAW)
    yield 'nine', nine()[:2]
    yield 'ten', example(False)[:2]
    yield 'wide', example(True)[:2]


def spell(text, raw, plan):
    # Check the actual ending on a strict factorization, from the marked dot to C.
    (p, m, s), (e, mode, c) = plan.segments[-2:]
    assert (p, m, e, mode) == (30, 13, 22, 4)
    s = s[s.index(DOT):]
    ys = [s[i:i+2] for i in range(0, len(s), 2)]+[bytes([i]) for i in c]
    xs, = {tuple(x for x, _ in row[-len(ys):]) for _, row in factors(text, raw, False)}
    q = b''.join(xs)
    assert raw.endswith(q) and q.endswith(s+c)
    q = q[:-len(s+c)]
    path = []
    d = 0
    for ch, x, y in zip(text[-len(xs):], xs, ys, strict=True):
        assert q and (q+y).startswith(x)
        q = (q+y)[len(x):]
        if ch.isascii():
            assert x == y
        else:
            r = word(ch, x, y)
            path.append(r)
            if len(y) == 1:
                d += r.d
    assert not q
    return d, joins(path)


def encode(data):
    return 'data:image/png;base64,'+base64.b64encode(data).decode()


def checked(text, raw):
    plans = [solve(text, raw, b, True) for b in range(3)]
    (d, j), = {spell(text, raw, plan) for plan in plans}
    result = dict(text=text, hex=raw.hex(), d=d, joins=j, count=len(text),
                  bits=[plan.bits for plan in plans])
    for name in ('base', 'expanded'):
        v, plan, png = certify(text, raw, 'H', name == 'expanded')
        result[name] = dict(v=v, bits=plan.bits, image=encode(png))
    assert result['base']['v'] > result['expanded']['v']
    for b, plan in enumerate(plans):
        v = (7, 10, 27)[b]
        assert len(stream(v, plan.segments)) == plan.bits
        render(text, raw, 'L', v, plan.segments)
    return result


def verify():
    Path('out').mkdir(exist_ok=True)
    data = {}
    for key, (text, raw) in inputs():
        item = checked(text, raw)
        print(key, item['d'], item['joins'], item['bits'],
              'H', item['base']['v'], item['expanded']['v'], flush=True)
        data[key] = item
    grid = []
    for band in range(3):
        rows = []
        for d in range(1, 6):
            row = []
            for k in CAPS:
                key = winner(d, k, band)
                feasible = [v['bits'][band] for v in data.values()
                            if v['d'] <= d and v['joins'] <= k]
                if key:
                    v = data[key]
                    assert v['d'] <= d and v['joins'] <= k
                    assert v['bits'][band] == min(feasible)
                    if d == 3:
                        assert min(feasible) == ascii_direct.PRICES[band][min(7, k)]
                else:
                    assert not feasible
                row.append(key)
            rows.append(row)
        grid.append(rows)
    assert len(data) == 16
    assert {key for page in grid for row in page for key in row if key} == data.keys()
    package = json.dumps(dict(grid=grid, data=data), ensure_ascii=True).replace('<', r'\u003c')
    template = Path('direct_map.html.in').read_text()
    assert template.count('/* QR_DATA */null') == 1
    out = Path('out/direct-map.html')
    out.write_text(template.replace('/* QR_DATA */null', package))
    print(out, '150 cells, 16 inputs, 80 two-reader renders')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
