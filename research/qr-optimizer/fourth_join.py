"""Sharp prices with four d on C and a join cap. See FOURTH_JOIN.md."""
from collections import defaultdict
from pathlib import Path

from cuts import factors, proofs
from emit import render, stream
from fourth_price import join_limits, prior
from fourth_witness import example
from larger import TMP, tables
from nojoin38 import DOT, inventory, word
from optimize import band_of, certify, solve
from pair_l import catalogue
from prefix_join import exclude
from projection import floor
from third_price import entries

ENTRY = bytes.fromhex('a7a7a1a4')
PRIOR = bytes.fromhex('b7a7a7')
TEXT = '”±‘Ąˇ恣·эА€эР€§ЈВ»'
RAW = bytes.fromhex('a1b1a1c0a1aea1b7eda7a1a4fdc088fdd088a7a3c2bb')


def joins(path):
    used = active = 0
    for r in path:
        used += bool(active & r.v)
        active = active & r.v or r.v
    return used


def local(rules):
    """The only entrance whose price needs improving, with dot base B7."""
    shared, words = inventory()
    assert {(r.x, r.y, r.d) for r in words} == set(rules)
    dot, = shared[DOT]
    assert dot.x == b'\xb7' and prior(ENTRY) == ({b'\xa7\xa7'}, 0)
    by_first = defaultdict(list)
    for r in words:
        by_first[r.x[0]].append(r)
    done = []

    def walk(q, d, path):
        if not q:
            assert len(path) == 10 and d == 4
            done.append(path)
            return
        if len(path) == 10:
            return
        for r in by_first[q[0]]:
            if d+r.d <= 4 and (q+r.y).startswith(r.x):
                walk((q+r.y)[len(r.x):], d+r.d, path+(r,))

    walk(ENTRY, 0, ())
    assert len(done) == 30
    assert min(map(joins, done)) == 2
    assert min(joins((dot,)+p) for p in done) == 3
    print('A7 A7 A1 A4, 30 completions at 80 bits, minimum joins 2 on C, 3 with B7')


def lower():
    TMP.mkdir(exist_ok=True)
    path = TMP/'fourth-join-words.txt'
    tables(path)
    _, pages = catalogue(path)
    local(pages[22])
    data = {}
    for page in (7, 22):
        for wrap in (False, True):
            current = entries(pages[page], wrap, 198, 4)
            assert len(current) == (0 if page == 7 else 3 if wrap else 2166)
            assert not data.keys() & current.keys()
            data.update(current)
    assert data[ENTRY] == 80
    # A different base dot word need not make the extra join. Update
    # just the B7 pre-dot entry, leaving all other limits unchanged.
    changed = dict(data)
    changed[ENTRY] = 85
    for band, limit, split, count in [(0, 291, 111, 5673), (2, 320, 132, 7545)]:
        allowed = join_limits(data, band, limit)
        revised = join_limits(changed, band, limit)
        assert len(allowed) == count and revised[PRIOR] == allowed[PRIOR]-5
        allowed[PRIOR] = revised[PRIOR]
        exclude(allowed, split, band)
        print('No plan fits', limit, 'bits at two joins', flush=True)


def suffix(text, raw, tail, expected):
    """Check the suffix on every strict spelling of this input."""
    assert text[-11] == '·' and tail.decode('cp1251') == text[-10:]
    paths = {tuple(word(c, x, y) for c, (x, _), y in zip(
        text[-11:], line[-11:], [DOT]+[bytes([b]) for b in tail], strict=True))
        for _, line in factors(text, raw, False)}
    path, = paths
    assert path[0].x == b'\xb7' and sum(r.d for r in path[1:]) == 4
    assert joins(path) == expected
    x = b''.join(r.x for r in path)
    assert raw.endswith(x) and x[3:] == DOT+tail
    q = x[:3]
    for r in path:
        assert q and (q+r.y).startswith(r.x)
        q = (q+r.y)[len(r.x):]
    assert not q


def witnesses():
    for wide in (False, True):
        text, raw, expanded, _ = example(wide)
        suffix(text, raw, expanded[-1][2], 3)
        print('Fourth-price control, three joins', text)
    out = Path('out/fourth-join')
    out.mkdir(exist_ok=True, parents=True)
    suffix(TEXT, RAW, RAW[-10:], 0)
    print('Zero joins', TEXT, RAW.hex())
    for expanded, prices in [(False, (560, 688, 688)), (True, (292, 315, 321))]:
        assert tuple(row['bits'] for row in proofs(TEXT, RAW, expanded)) == prices
        kind = 'expanded' if expanded else 'strict'
        for b, version in enumerate((5, 10, 27)):
            plan = solve(TEXT, RAW, b, expanded)
            assert len(stream(version, plan.segments)) == plan.bits == prices[b]
            if expanded:
                assert floor(TEXT, RAW, b) == plan.bits
                assert plan.segments == ((29, 13, RAW[:6]), (4, 4, RAW[6:8]),
                                         (29, 4 if b == 0 else 13, RAW[8:10]),
                                         (30, 13, DOT), (22, 4, RAW[-10:]))
            png = render(TEXT, RAW, 'L', version, plan.segments)
            (out/f'{kind}-{version}-L.png').write_bytes(png)
        print('Both readers at 5-L, 10-L, 27-L', kind, prices, flush=True)
    for level in 'LMQH':
        v, base, before = certify(TEXT, RAW, level, False)
        w, plan, after = certify(TEXT, RAW, level, True)
        assert v > w and band_of(v) == 0 and (base.bits, plan.bits) == (560, 292)
        (out/f'best-strict-{level}.png').write_bytes(before)
        (out/f'best-expanded-{level}.png').write_bytes(after)
        print('Minimum versions at', level, v, 'to', w, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    witnesses()
    lower()
