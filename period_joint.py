"""The third incompatible price and sharp two-symbol limits at 26 and 40."""
from collections import Counter
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import factors
from kanji_cut import segments
from larger import tables
from mappings import CODECS, alphabet, decode1
from optimize import capacity, certify, solve
from period import example, implicit, price
from period_gap import exceptional
from period_tier import CORES, path
from projection import floor

OUT = Path('out/period-joint')
LIMITS = {26: (1007, 776, 545, 426), 40: (2196, 1730, 1229, 936)}


def parse(line, band):
    # Recover the actual letters independently of the interval search.
    _, score, first, *rules, last = line.split()
    assert first == last == '0'
    text, raw, base, t = '', b'', b'', 0
    for rule in rules:
        tag, pair = rule.split('=')
        a, m = map(int, tag.split('.'))
        x, y = map(bytes.fromhex, pair.split('/'))
        assert min(x+y) >= 128 and raw.startswith(base)
        c = decode1(y, CODECS[a] if m == 4 else 'euc_kr' if a == 30 else 'gb2312')
        assert c
        text += c
        base += x
        raw += y
        t += (len(y)-1)*(m == 4)
    assert base == raw and rules[0] == '26.4=d8/d8b7'
    residue, points = map(int, score.split('+'))
    assert residue == t%3 and points%3 == 0
    y = price(t, band)+points//3
    ((g, row),) = factors(text, raw, False)
    assert not g and row[0][1] == {(24, 4)} and row[-1][1] == {(26, 4)}
    x = segments(row, band)
    assert x == solve(text, raw, band, False).bits
    return t, x-y


def check(b, lines, last=False):
    cap = 640 if last else (575, 653, 659)[b]
    for rev, line in enumerate((lines[0], lines[-1])):
        tag, direction, ceiling, n, m, *best = line.split()
        assert (tag, int(direction), int(ceiling)) == ('result', rev, cap)
        if rev:
            assert list(map(int, best)) == [cap+1]*3
        print('Width', b, line)
    calls = 1562 if last else (6672, 3513, 3513)[b]
    assert lines[-2] == f'calls {calls}'
    if last:
        assert b == 1
        assert all(line.startswith('path 1+') for line in lines[1:-2])
    old, above, edge, crossing = [], Counter(), Counter(), Counter()
    for line in lines[1:-2]:
        tag, score, start, *rules, end = line.split()
        residue, points = map(int, score.split('+'))
        assert tag == 'path' and start == '0'
        if end == '1':
            assert rules[-1] == '13.4=e0b898/b8' and points in (9, 33)
            assert all(min(bytes.fromhex(r.split('=')[1].replace('/', ''))) >= 128 for r in rules)
            crossing[points] += 1
            continue
        assert end == '0'
        if points == 33:
            pair = parse(line, b)
            if rules[-1].startswith('29.'):
                assert pair == (3, 47)
            else:
                assert rules[-1].split('.')[0] in ('15', '22')
            above[pair] += 1
        elif points == 48:
            assert last and rules[-1].split('.')[0] in ('15', '22')
            edge[parse(line, b)] += 1
        elif points == 9:
            assert not b and parse(line, b) == (3, -25)
        else:
            old.append(line)
    assert sorted(old) == sorted(path(*pair) for pair in CORES if not last or pair[0] == 1)
    if last:
        assert edge == {(4, 104): 1, (1, 136): 3, (1, 104): 2, (1, 72): 1}
        assert above == {(4, 156): 15}
    elif b:
        assert above == {(3, -25-2*b): 1, (4, 156): 15, (5, 188): 15}
        assert crossing == {33: 32}
    else:
        assert above == {(1, -1): 2, (2, -25): 1, (2, 23): 3, (3, -1): 3,
                         (3, 47): 2, (4, -1): 1, (4, 116): 15, (5, -1): 1, (5, 140): 15}
        assert crossing == {9: 32, 33: 80}
    print('Calls', calls, 'crossings by score increment', sorted(crossing.items()))
    print('At +11 (core t, strict minus expanded), counts', sorted(above.items()))
    if last:
        print('At +16 and residue 1', sorted(edge.items()))
    print(flush=True)


def search():
    implicit(dict(alphabet()), 659)
    with TemporaryDirectory() as tmp:
        exe, rules = Path(tmp)/'period', Path(tmp)/'rules'
        tables(rules)
        run(['g++', '-O3', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
             'period.cpp', '-o', exe], check=True)
        for b, ceiling in enumerate((575, 653, 659, 640)):
            i = b if b < 3 else 1
            args = [exe, str(i), str(ceiling), '--tier']+(['15'] if b < 3 else ['16', '1'])
            with rules.open() as f:
                lines = check_output(args, stdin=f, text=True)
            check(i, lines.splitlines(), b == 3)


def narrow(t):
    assert t >= 2
    text, raw = example(t)
    return text[:-8]+'ط·”Ī‘Ρџ', raw[:-11]+bytes.fromhex('d8b7a1a4a1cea1d19f')


def wider(t):
    q, r = divmod(t-3, 3)
    assert t >= 5 and r in (0, 2)
    prefix = '😀'*q+('☃' if r else '')
    text, raw, _ = exceptional(0)
    return prefix+text, prefix.encode()+raw


def large_gap(t):
    # k=4 or 5 according to the desired residue.
    assert t >= 4
    k = 5 if t%3 == 2 else 4
    q, r = divmod(t-k, 3)
    assert r in (0, 2)
    prefix = '😀'*q+('☃' if r else '')
    text = 'ط'+'·'*(k-3)+'‘Є‘РяР’В¤'
    raw = bytes.fromhex('d8b7'+'c2b7'*(k-4)+'a1a4e28098d08491d0ffd092c2a4')
    return prefix+text, prefix.encode()+raw


def samples():
    OUT.mkdir(exist_ok=True, parents=True)
    for t in range(2, 17):
        text, raw = narrow(t)
        assert solve(text, raw, 0).bits == price(t, 0)+11
        assert solve(text, raw, 0, False).bits == price(t, 0)+34
        if t >= 4:
            text, raw = large_gap(t)
            for b in range(3):
                assert solve(text, raw, b).bits == price(t, b)+11
        if t >= 5 and t%3 != 1:
            text, raw = wider(t)
            for b in (1, 2):
                assert solve(text, raw, b).bits == price(t, b)+11
                assert solve(text, raw, b, False).bits == price(t, b)+18-2*b
    print('Third price controls through t=16')
    for text, raw, b in [(*narrow(2), 0), (*wider(5), 1), (*wider(5), 2),
                         (*large_gap(4), 1), (*large_gap(4), 2), (*large_gap(8), 0)]:
        for flag in (False, True):
            rows = list(factors(text, raw, flag))
            assert len(rows) == 1+flag and not any(g for g, _ in rows)
            assert solve(text, raw, b, flag).bits == min(segments(row, b) for _, row in rows)
        print('Whole-segment control', text, b)
    for level, t in zip('LMQH', (154, 117, 79, 55), strict=True):
        cap = capacity(9, level)
        assert price(t, 0)+34 <= cap and price(t+1, 0)+34 > cap
        text, raw = narrow(t)
        for flag, label in ((False, 'base'), (True, 'expanded')):
            v, plan, png = certify(text, raw, level, flag)
            assert v == 9 and plan.bits == price(t, 0)+(11 if flag else 34)
            (OUT/f'9-{level}-{label}.png').write_bytes(png)
            print('Narrow', level, t, label, v, plan.bits, 'capacity', cap)
    for family, t, level in ((narrow, 7, 'L'), (large_gap, 8, 'H')):
        text, raw = family(t)
        y = price(t, 0)+11
        assert floor(text, raw, 0) == y
        for flag, name in ((False, 'base'), (True, 'expanded')):
            v, plan, png = certify(text, raw, level, flag)
            assert plan.bits == y+(23 if family == narrow else 164)*(not flag)
            (OUT/f'{family.__name__}-{t}-{level}-{name}.png').write_bytes(png)
            print(family.__name__, t, text, raw.hex(), name, v, level, plan.bits, flush=True)


def endpoints():
    OUT.mkdir(exist_ok=True, parents=True)
    for v, ts in LIMITS.items():
        b = 1+(v == 40)
        for level, t in zip('LMQH', ts, strict=True):
            cap = capacity(v, level)
            for u in range(t+1, t+4):
                free = cap-price(u, b)
                if free < 0:
                    break
                assert free < 11 or (u%3 == 1 and (free <= 15 or (b == 1 and free == 16)))
            assert price(u, b) > cap
            text, raw = wider(t)
            for flag, tag in ((False, 'base'), (True, 'expanded')):
                w, plan, png = certify(text, raw, level, flag)
                cost = price(t, b)+(11 if flag else 18-2*b)
                assert w == v and plan.bits == cost <= cap
                if flag:
                    assert plan.segments[1][0:2] == (30, 13)
                (OUT/f'{v}-{level}-{tag}.png').write_bytes(png)
                print(v, level, 't', t, tag, cost, 'capacity', cap, 'both readers', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
    samples()
    endpoints()
