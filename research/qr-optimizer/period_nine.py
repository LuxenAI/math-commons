"""Four sharp joint limits for width 1-9. See PERIOD_NINE.md."""
from collections import Counter
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from cuts import words
from kanji_cut import segments
from larger import tables
from mappings import CODECS, alphabet, decode1
from optimize import capacity, certify, solve
from period import implicit, price
from period_early import PREFIX, compile_search
from period_joint import narrow
from projection import floor


def inspect(line):
    tag, score, before, *labels, after = line.split()
    j, increment = map(int, score.split('+'))
    assert tag == 'path' and before == '0' and after in ('0', '1')
    assert labels[0] == '26.4=d8/d8b7'
    assert increment in (0, 9, 24, 33, 48, 57, 72)
    row, t, bits, last, queue = [], 0, 0, None, b''
    for index, rule in enumerate(labels):
        page, pair = rule.split('=')
        a, m = map(int, page.split('.'))
        x, y = map(bytes.fromhex, pair.split('/'))
        if increment <= 54:
            assert min(x+y) >= 128
        code = CODECS[a] if m == 4 else 'euc_kr' if a == 30 else 'gb2312'
        c = decode1(y, code)
        assert c is not None and (a, m) in words(c, True, 0)[y]
        choices = words(c, False, 0)[x]
        assert choices
        row.append((x, choices))
        t += (len(y)-1)*(m == 4)
        if last != (a, m):
            bits += 12*(not last or last[0] != a)+(16 if m == 13 else 12)
        bits += len(y)*8 if m == 4 else 13
        last = a, m
        z = queue+y
        if index < len(labels)-1:
            assert z.startswith(x) and len(z) > len(x)
            queue = z[len(x):]
        else:
            assert x.startswith(z) and len(x)-len(z) == int(after)
    assert t%3 == j and price(t, 0)+increment//3 == bits
    assert row[0][1] == {(24, 4)} and row[-1][1] == {(26, 4)}
    assert m == 4 and t <= 12
    if after == '1' and a in (13, 16):
        assert increment >= 9
        return 'crossing', 0
    if after == '1':
        assert a == 20 and increment == 57
    else:
        assert a in (4, 6, 7, 8, 15, 22, 24, 29)
    # The minimum number of strict bits on precisely the displayed
    # word sequence, requiring 24 on the left. The initial D8 precludes
    # any all-implicit strict plan.
    xbits = segments(row, 0)
    # Within the retained part the strict words total one byte more
    # than the expanded words in a crossing.
    base = 3*xbits-32*(t+int(after))
    if base > 608:
        return 'core alone', base
    assert increment >= 9
    if after == '1':
        # Only one crossing on 20 survives the strict score.
        assert a == 20 and t == 2 and x[len(z):] == b'\xbd'
        assert 3*bits-32*t+24 > 608
        return 'BD crossing', 0
    assert a in (8, 15, 22, 24)
    # u indicates at least one extra Byte byte in the prefix.
    # h indicates a high byte in the final single-byte extension.
    for u in (0, 1):
        for h in (0, 1):
            if base+72*u+96*h > 608:
                continue
            if xbits+24*(u+h) < bits:
                continue
            assert u == h == 0 and t in (1, 2)
            assert increment == 48 and xbits == price(t, 0)+18
            return 'short equality', t
    return 'exterior', 0


def check(lines):
    parts = [i for i, line in enumerate(lines) if line.startswith('result ')]
    assert parts == [0, 1095]
    assert lines[0] == 'result 0 608 4666233 1011992 531 514 530'
    assert lines[1094] == 'calls 39923'
    assert lines[1095] == 'result 1 608 2326090 121106 579 595 609'
    assert len(lines) == 1100 and lines[-1] == 'calls 6193'
    values = Counter()
    for line in lines[1:1094]:
        case, charge = inspect(line)
        values[case, charge] += 1
    assert values['crossing', 0] == 404 and values['BD crossing', 0] == 1
    assert values['exterior', 0] == 49
    assert values['short equality', 1] == 2 and values['short equality', 2] == 1
    alone = [(v, n) for (case, v), n in values.items() if case == 'core alone']
    assert sum(n for _, n in alone) == 636 and min(v for v, _ in alone) == 632
    print('Forward 1093, core alone excludes 636, minimum score in this group 632')
    print('Crossings 404 singleton, 1 BD. Exterior excludes 49. Short cases 2 and 1.')
    for line in lines[1096:-1]:
        assert line.startswith('path 0+57 1 26.4=bd/bdbdef ')
        assert all(min(bytes.fromhex(x.split('=')[1].replace('/', ''))) >= 128
                   for x in line.split()[3:-1])
    print('Reverse 3, all require an impossible UTF-8 overhang', flush=True)


def search():
    implicit(dict(alphabet()), 608)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        table = folder/'rules'
        tables(table)
        engine = compile_search(folder, True, True)
        with table.open() as f:
            result = run([engine, '0', '608', '--tier', '26'], stdin=f,
                         capture_output=True, text=True, check=True)
        assert result.stderr.splitlines() == PREFIX
        check(result.stdout.splitlines())


SHORT = ((1, 'ط·”Ī”Ρџ', 'd8b7a1a4a1b1cea1d19f'),
         (2, 'ط·”¤§¤Гø', 'd8b7a1a4a1b1a1e8a7a4c3b8'))


def boundaries():
    out = Path('out/period-joint')
    out.mkdir(exist_ok=True, parents=True)
    count = 0
    for t, text, raw in SHORT:
        y = price(t, 0)+16
        for level in 'LMQH':
            for v in range(1, 10):
                cap = capacity(v, level)
                for n in range(4, 600):
                    for letter, cost in (('7', 14+(10*n+2)//3), ('B', 13+(11*n+1)//2)):
                        if cost >= 8*n or cost+y != cap:
                            continue
                        count += 1
                        content, data = text+letter*n, bytes.fromhex(raw)+letter.encode()*n
                        if n <= 18:
                            assert floor(content, data, 0) == cap
                        for flag, tag in ((False, 'base'), (True, 'expanded')):
                            assert solve(content, data, 0, flag).bits == cap+2*(not flag)
                            w, plan, png = certify(content, data, level, flag)
                            assert w == v+int(not flag)
                            (out/f'edge-{v}-{level}-{t}-{letter}-{tag}.png').write_bytes(png)
                            if flag:
                                assert plan.bits == cap and plan.segments[1][0:2] == (30, 13)
                            else:
                                before = plan.bits
                        print('Edge', v, level, t, n, letter, before, cap, 'both readers', flush=True)
    assert count == 37
    print('Two-bit version drops', count, flush=True)


def limits():
    out = Path('out/period-joint')
    out.mkdir(exist_ok=True, parents=True)
    for t, text, raw in SHORT:
        data = bytes.fromhex(raw)
        for flag, label in ((False, 'base'), (True, 'expanded')):
            v, plan, png = certify(text, data, 'H', flag)
            assert plan.bits == price(t, 0)+(16 if flag else 18)
            if flag:
                assert plan.segments[1][0:2] == (30, 13)
                assert floor(text, data, 0) == plan.bits
                assert sum(len(x)-len(x.decode(CODECS[a])) for a, m, x in plan.segments if m == 4) == t
            (out/f'short-{t}-H-{label}.png').write_bytes(png)
            print('Short', t, text, raw, label, v, 'H', plan.bits)
    for level, t in zip('LMQH', (154, 117, 79, 55), strict=True):
        cap = capacity(9, level)
        assert price(t+1, 0)+26 == cap and t+1 >= 55
        text, raw = narrow(t)
        for flag, label in ((False, 'base'), (True, 'expanded')):
            v, plan, png = certify(text, raw, level, flag)
            assert plan.bits == price(t, 0)+(11 if flag else 34)
            assert v == 9 and plan.bits <= cap and solve(text, raw, 0, flag) == plan
            if flag:
                assert plan.segments[1][0:2] == (30, 13)
                assert sum(len(x)-len(x.decode(CODECS[a])) for a, m, x in plan.segments if m == 4) == t
            (out/f'9-{level}-{label}.png').write_bytes(png)
            print('9', level, 't', t, label, plan.bits, 'capacity', cap, 'both readers', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
    limits()
    boundaries()
