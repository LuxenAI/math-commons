"""Optimal strict saving under a prescribed expanded budget over P(t)."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from cuts import factors, words
from kanji_cut import segments
from larger import tables
from mappings import CODECS, SINGLE, alphabet, units
from optimize import band_of, capacity, certify, solve
from period import example, price
from period_early import PREFIX, compile_search
from period_fit import second
from period_joint import large_gap
from period_nineteen import example as at19
from period_spectrum import witness as from_spectrum
from period_strict import catalog, contacts, parse, score
from period_tier import BASE, OPEN, prices, witness as at8
from projection import floor

OUT = Path('out/period-budget')
CAP = (629, 689, 695)


def optimum(t, b, budget):
    """Maximum saving and least excess needed to reach it."""
    if b not in range(3) or t < 1 or not 0 <= budget <= 27:
        raise ValueError
    h = OPEN[b]
    repeat = t % 3 == 2
    # Only the winning pair needs a construction.
    low = BASE[b]+h*((t > 1)+(t >= 5 and repeat))
    pairs = [(low+h*j, 8*j) for j in range(4)]
    if t >= 4:
        mid = h*(5+(t > 4)+(t >= 8 and repeat))-4
        pairs.extend([(mid, 11), (mid+2*h, 19), (mid+3*h, 27)])
    if repeat:
        pairs.append(((167, 218, 220)[b]+h*(t > 2), 24))
    return max((v for v in pairs if v[1] <= budget), key=lambda v: (v[0], -v[1]))


def witness(t, b, budget):
    gap, d = optimum(t, b, budget)
    if d == 0:
        return (second if t >= 5 and t%3 == 2 else example)(t)
    if d == 8:
        return at8(t, max(prices(t)))
    if d == 11:
        return large_gap(t)
    if d == 16:
        return from_spectrum(t, b, 16, gap)
    if d == 19:
        return at19(t, b)
    if d == 27:
        s, z = at19(t, b)
        return s+'В', z+b'\xc2'
    assert d == 24 and t in (1, 2, 3, 5)
    if t == 1:
        return 'ط·”Ī§Ļ§ІРРЏ', bytes.fromhex('d8b7a1a4a1b1cfa7a6a7b2d0d08f')
    if t == 3:
        return '߿ط··”Ī§Ļ§ІРЏ', bytes.fromhex('dfbfd8b7c2b7a1a4a1b1cfa7a6a7b2d08f')
    p = '😀'*(t == 5)
    return p+'ط·‘Є‘РяР’ВВ»', p.encode()+bytes.fromhex('d8b7a1a4a1aed08491d0ffd092c2c2bb')


def check_examples():
    for b in range(3):
        checked = 0
        for t in range(1, 16):
            for diff, d in sorted({optimum(t, b, budget) for budget in range(28)}):
                text, raw = witness(t, b, d)
                y = price(t, b)+d
                for flag in (False, True):
                    plan = solve(text, raw, b, flag)
                    rows = list(factors(text, raw, flag))
                    assert rows and all(not g for g, _ in rows)
                    cost = min(segments(row, b) for _, row in rows)
                    assert cost == plan.bits == y+diff*(not flag), (b, t, d, flag, plan.bits, y, diff, text)
                assert any((a, m) == (30, 13) and z.startswith(b'\xa1\xa4') for a, m, z in plan.segments)
                assert sum(len(z)-len(z.decode(CODECS[a])) for a, m, z in plan.segments if m == 4) == t
                checked += 1
            if t <= 8:
                print('Band', b, 't', t, [optimum(t, b, d)[0] for d in (0, 8, 11, 16, 19, 24, 27)])
        print('Band', b, 'distinct optima through t=15', checked, flush=True)


def traversal():
    """Build the two long lists. Reuse the longer first-band search."""
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rules = folder/'rules'
        tables(rules)
        engine = compile_search(folder, True, True)
        for b in (1, 2):
            with rules.open() as f:
                result = run([engine, str(b), str(CAP[b]), '--tier', '27'], stdin=f,
                             capture_output=True, text=True, check=True)
            assert result.stderr.splitlines() == PREFIX
            (OUT/f'contacts-{b}.txt').write_text(result.stdout)


def boundaries():
    catalog()
    assert words('ｽ', False, 0) == {b'\xbd': {(20, 4)}, b'\xef\xbd\xbd': {(26, 4)}}
    assert b'\xbd'.decode(CODECS[20]) == 'ｽ'
    for c, _ in alphabet():
        assert not units(c).get(20, b'').startswith(b'\xef')
    for c in '😀߿☃':
        assert words(c, True, 0) == {c.encode(): {(26, 4)}}
    print('Shift JIS BD can only repeat the deficit. EF cannot start a following word.')


def proof(b):
    file = contacts(0, 629) if not b else OUT/f'contacts-{b}.txt'
    lines = file.read_text().splitlines()
    print('Band', b, 'SHA-256', sha256(file.read_bytes()).hexdigest(), flush=True)
    assert lines[0].startswith(f'result 0 {CAP[b]} ')
    assert lines[-1] == ('calls 6154' if b else 'calls 9718')
    assert max(score(t, b) for t in (1, 2, 3))+81 <= CAP[b]
    counts = Counter()
    high = {}
    reverse = False
    for line in lines:
        if line.startswith('result 1 '):
            assert line.startswith(f'result 1 {CAP[b]} ')
            reverse = True
        if not line.startswith('path '):
            continue
        points = int(line.split()[1].split('+')[1])
        if points > 81:
            assert not b
            continue
        if reverse:
            assert points >= 57 and line.split()[2:4] == ['1', '26.4=bd/bdbdef']
            counts['reverse'] += 1
            continue
        row, k, y, a, m, tail = parse(line, b)
        delta = y-price(k, b)
        assert 1 <= k <= 11 and m == 4 and 0 <= delta <= 27
        if tail:
            counts[a] += 1
            if a in (13, 16):
                if delta+OPEN[b] <= 27:
                    assert (b, delta, a, tail) == (0, 3, 13, b'\x98')
                    assert 3*y-32*k+3*OPEN[b]+32 > score(k+2, b)+81
            else:
                assert a == 20 and tail == b'\xbd' and delta >= 19
            continue
        counts['aligned'] += 1
        assert a in SINGLE or a == 29
        assert row[-1][1] == {(26, 4)}
        x = segments(row, b)
        tag = (k, delta, a == 29)
        high[tag] = max(x-y, high.get(tag, -10000))
    assert counts == ({'aligned': 1583, 13: 1350, 16: 88, 20: 21, 'reverse': 26} if not b else
                      {'aligned': 677, 13: 380, 16: 24, 20: 7, 'reverse': 1})
    print('Contacts', dict(counts), 'distinct (k, excess, GB ending)', len(high))
    for t in range(1, 15):
        table = [-1]*28
        for (k, delta, gb), gap in high.items():
            if k > t:
                continue
            r = (0, 16, 8)[(t-k)%3]
            overhead = score(k, b)+r-score(t, b)
            assert overhead in (0, 24)
            for suffix in (0, 1):
                if suffix and gb and k == t:
                    continue
                lower = delta+overhead//3+8*(suffix and not gb)
                ceiling = gap+OPEN[b]*((t > k)+suffix)
                if not b and t == 5 and lower <= 23 and ceiling >= 188:
                    # A 253-bit L candidate needs this saving. Its remaining
                    # four bits above the core excess cannot be spent.
                    assert delta == lower == 19 and k in (4, 5) and not suffix
                for d in range(lower, 28):
                    table[d] = max(table[d], ceiling)
        for d in range(28):
            g, cost = optimum(t, b, d)
            assert table[d] == g and table.index(g) == cost, (b, t, d, g, table)
        if t > 11:
            assert all(optimum(t, b, d) == optimum(t+3, b, d) for d in range(28))
    print('All budgets through 27, t=1..14 and subsequent residues matched', flush=True)


# Witness counts for the largest grid savings, by expanded width and level.
AREA = ((5, 2, 26, 7), (296, 140, 86, 68), (1052, 797, 557, 446))


def version_bound(b, v, level):
    """An upper bound on the strict version for a fixed expanded version."""
    stop = (9, 26, 40)[b]
    cap = capacity(v, level)
    t = 1
    bound = 0
    while price(t, b) <= cap:
        d = min(27, cap-price(t, b))
        bound = max(bound, price(t, b)+d+optimum(t, b, d)[0])
        t += 1
    if not bound:
        return None
    if bound <= capacity(stop, level):
        return next(w for w in range(v, stop+1) if capacity(w, level) >= bound)
    if b == 2:
        return 40  # Comparison requires an encodable strict symbol.
    wide = (24*bound+52)//19 if not b else 11*bound//10
    return next(w for w in range(stop+1, (26, 40)[b]+1) if capacity(w, level) >= wide)


def least_price(b, level, before, y):
    # Any smaller expanded price must let the strict symbol fit before-1.
    target = capacity(before-1, level)
    t = 1
    while price(t, b) < y:
        p = price(t, b)
        d = min(27, y-p-1)
        upper = p+d+optimum(t, b, d)[0]
        if upper > target:
            assert (b, level, y, t, d, upper) == (0, 'L', 254, 5, 23, 441)
            # proof() excludes this last case by congruence.
            assert p+d-1+optimum(t, b, d-1)[0] <= target
        t += 1


def area_checks():
    for b, (start, stop) in enumerate(((1, 9), (10, 26), (27, 40))):
        for level, t in zip('LMQH', AREA[b], strict=True):
            bounds = [(v, w) for v in range(start, stop+1) if (w := version_bound(b, v, level))]
            budget = 24 if b == 0 and level == 'L' else 27
            text, data = witness(t, b, budget)
            diff, d = optimum(t, b, budget)
            y = price(t, b)+d
            for flag, tag in ((False, 'strict'), (True, 'expanded')):
                version, plan, png = certify(text, data, level, flag)
                assert band_of(version) == b and plan.bits == y+diff*(not flag)
                (OUT/f'{t}-{level}-{tag}.png').write_bytes(png)
                if not flag:
                    before = version
            if b == 0:
                assert floor(text, data, b) == y
            assert (version, before) in bounds
            assert all((17+4*before)*(17+4*v) > (17+4*version)*(17+4*w)
                       for v, w in bounds if v != version)
            assert before > start
            least_price(b, level, before, y)
            gain = 100*(1-((17+4*version)/(17+4*before))**2)
            print('Band', b, level, 't', t, 'prices', y+diff, y, 'versions', before, version,
                  'grid saving', f'{gain:.4f}%', 'minimum price at peak, both readers', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    options = ArgumentParser()
    options.add_argument('--rebuild', action='store_true',
                         help='run the two additional wide inverse searches')
    OUT.mkdir(parents=True, exist_ok=True)
    if options.parse_args().rebuild:
        traversal()
    boundaries()
    for band in range(3):
        proof(band)
    check_examples()
    area_checks()
