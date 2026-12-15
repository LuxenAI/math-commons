"""Sharp isolated Kanji prices for the other two QR count widths."""
from pathlib import Path
from subprocess import run, check_output
from tempfile import TemporaryDirectory

from cuts import factors
from emit import stream, render
from kanji_cut import example, boundary, segments
from larger import tables
from optimize import capacity, solve, certify, offers, band_of

RETAINED = (241, 283, 285)
BASE = (264, 314, 316)
FIRST = (4, 5, 6)
LAST = (123, 820, 1795)


def inverse(table):
    # A transition of page 30 immediately before the last 20 would
    # have to produce a lead in this finite backwards closure.
    rows = []
    for line in table.read_text().splitlines():
        x, y, a, *_ = line.split()
        if a in ('20', '30'):
            rows.append((bytes.fromhex(x), bytes.fromhex(y), int(a)))
    for step, end, want in [(1, 'efbd', ['efbd', 'bdef', 'efbdbdef']),
                            (-1, 'af', ['af', 'afbdef'])]:
        seen = set()
        todo = [bytes.fromhex(end)]
        while todo:
            r = todo.pop()
            if r in seen:
                continue
            seen.add(r)
            for x, y, a in rows:
                z, target = x[::step]+r, y[::step]
                if len(z) > len(y) and z.endswith(target):
                    assert a == 20
                    todo.append(z[:-len(y)])
        assert seen == set(map(bytes.fromhex, want))
        print('Page 20 inverse closure', step, sorted(want), 'no preceding S', flush=True)


def search():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        table, exe = folder/'rules', folder/'cut'
        tables(table)
        boundary(table)
        inverse(table)
        run(['g++', '-O3', '-Wall', '-Wextra', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
             'cut_price.cpp', '-o', exe], check=True)
        for b in (1, 2):
            with table.open() as inp:
                lines = check_output([exe, f'kanji-{b}'], stdin=inp, text=True).splitlines()
            assert len(lines) == 4
            for rev in (0, 1):
                a, r = lines[2*rev:2*rev+2]
                print(b, a, flush=True)
                print(b, r, flush=True)
                assert a.startswith(f'inverse {rev} ')
                tag, direction, last, single, visits, reached, cost = r.split()
                assert (tag, direction, last, single) == ('result', str(rev), '1', '0')
                assert 0 < int(visits) <= int(reached) and int(cost) == RETAINED[b]+rev


def price(k, b, strict):
    return (BASE[b] if strict else RETAINED[b]+12+2*b)+13*k


def family():
    text, raw, _ = example(0)
    for expanded in (False, True):
        choices = offers('漢', expanded)
        assert min(map(len, choices)) == 2
        assert not {w[0] for w in choices}.intersection(raw)
        assert all(w == b'\x8a\xbf' or w[0] != 0x8a for w in choices)
        assert {a for a in choices[b'\x8a\xbf'] if a[0] >= 0} == {(20, 4), (20, 8)}
        paths = list(factors(text, raw, expanded))
        assert len(paths) == 1+expanded and not any(g for g, _ in paths)
        for b in range(3):
            pair = (b'\x8a\xbf', {(20, 4), (20, 8)})
            k = FIRST[b]
            prices = [segments(path+[pair]*k, b) for _, path in paths]
            assert min(prices) == price(k, b, not expanded)
            # After the first threshold the price grows by exactly
            # 13 per cell. Every prefix is declared by the first word.
            assert all(all(a for a, _ in path[0][1]) for _, path in paths)
            text1, raw1, _ = example(LAST[b])
            assert solve(text1, raw1, b, expanded).bits == price(LAST[b], b, not expanded)
            print('Band', b, 'expanded', expanded, 'at', k, prices, 'through', LAST[b])
    for b, v in enumerate((9, 26, 40)):
        assert price(LAST[b], b, False) <= capacity(v, 'L') < price(LAST[b]+1, b, False)
        assert LAST[b] < 1 << (8+2*b)


def examples(dest):
    for b, v in ((1, 10), (2, 27)):
        for k in (FIRST[b]-1, FIRST[b]):
            t, r, parts = example(k)
            meld = parts[:-2]+[(20, 4, parts[-2][2]+parts[-1][2])]
            separate, merged = (len(stream(v, words)) for words in (parts, meld))
            assert separate == price(k, b, False)
            assert merged == separate+3*k-12-2*b
            assert (separate < merged) == (k == FIRST[b])
            assert solve(t, r, b).bits == min(separate, merged)
            base = solve(t, r, b, False)
            assert base.bits == price(k, b, True)
            for name, words in [('base', base.segments), ('kanji', parts), ('byte', meld)]:
                (dest/f'v{v}-{k}-Q-{name}.png').write_bytes(render(t, r, 'Q', v, words))
            print('Fixed version Q', v, 'k', k, 'base', base.bits, 'Kanji', separate,
                  'Byte', merged, 'both readers passed', flush=True)


def upgrades(dest):
    counts = []
    for b, lo, hi in [(1, 10, 26), (2, 27, 40)]:
        for level in 'LMQH':
            shown = set()
            drops = extra = 0
            for v in range(lo, hi+1):
                c = capacity(v, level)
                for k in range(FIRST[b], LAST[b]+1):
                    if not price(k, b, False) <= c < price(k, b, True):
                        continue
                    assert price(k, band_of(v-1), False) > capacity(v-1, level)
                    t, raw, parts = example(k)
                    w, small, reduced = certify(t, raw, level)
                    assert w == v and small.bits == price(k, b, False)
                    assert list(small.segments) == parts
                    shown.add(v)
                    (dest/f'{k}-{level}-expanded.png').write_bytes(reduced)
                    if v == 40:
                        assert solve(t, raw, b, False).bits == price(k, b, True)
                        extra += 1
                        x, u = price(k, b, True), 'no-fit'
                    else:
                        u, base, original = certify(t, raw, level, False)
                        x = base.bits
                        assert u == v+1 and x == price(k, band_of(u), True)
                        (dest/f'{k}-{level}-base.png').write_bytes(original)
                        drops += 1
                    print('Cells', k, level, 'versions', u, w, 'bits', x, small.bits,
                          'both readers passed', flush=True)
            assert shown == set(range(lo, hi+1))
            counts.append((drops, extra))
    assert counts == [(21, 0), (20, 0), (24, 0), (23, 0),
                      (15, 1), (15, 1), (17, 2), (13, 2)]
    print('Counts by band and L M Q H', counts)
    print('148 version drops, six new fits, 314 renders including 12 controls')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    dest = Path('out/kanji-widths')
    dest.mkdir(exist_ok=True, parents=True)
    family()
    examples(dest)
    upgrades(dest)
    search()
