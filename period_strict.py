"""Check the lower bound in PERIOD_STRICT.md. Run strict_limits.py for the witnesses."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from functools import cache
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from cuts import words
from kanji_cut import segments
from larger import tables
from mappings import CODECS, SINGLE, alphabet, decode1, units
from optimize import HEADER
from period import implicit, price
from period_early import PREFIX, compile_search
from strict_limits import least


def catalog():
    starts = Counter()
    for c, _ in alphabet():
        if ord(c) < 128:
            continue
        options = words(c, False, 0)
        assert options[c.encode()] == {(26, 4)}
        for a, y in units(c).items():
            if a == 20 and y.startswith(b'\xbd'):
                assert len(y) == 1
            if y.startswith(b'\x98') and len(y) > 1:
                starts[a, len(y), y[1:] in options] += 1
    assert starts == {(20, 2, False): 145}
    print('UTF-8 identities checked. 145 multibyte words starting 98, no singleton matches.')


def score(k, b):
    return 3*price(k, b)-32*k


@cache
def rule(token):
    label, pair = token.split('=')
    a, m = map(int, label.split('.'))
    x, y = map(bytes.fromhex, pair.split('/'))
    codec = CODECS[a] if m in (4, 8) else 'euc_kr' if a == 30 else 'gb2312'
    c = decode1(y, codec)
    assert c and c != '\ufeff' and (a, m) in words(c, True, 0)[y]
    choices = words(c, False, 0)[x]
    assert choices
    return a, m, x, y, choices


def parse(line, b, *, big5=False):
    tag, score_tag, before, *labels, after = line.split()
    j, points = map(int, score_tag.split('+'))
    assert tag == 'path' and before == '0' and after in ('0', '1')
    assert labels[0] == ('28.4=a1/a1a5' if big5 else '26.4=d8/d8b7')
    assert any(r.startswith('30.13=') and r.endswith('/a1a4') for r in labels)
    row, k, bits, last, queue = [], 0, 0, None, b''
    for i, label in enumerate(labels):
        a, m, x, y, choices = rule(label)
        row.append((x, choices))
        k += (len(y)-1)*(m == 4)
        if last != (a, m):
            bits += 12*(not last or last[0] != a)+HEADER[m][b]
        bits += len(y)*8 if m == 4 else 13
        last = a, m
        z = queue+y
        if i+1 < len(labels):
            assert z.startswith(x) and len(z) > len(x)
            queue = z[len(x):]
        else:
            assert x.startswith(z) and len(x)-len(z) == int(after)
    assert k%3 == j and 3*(bits-price(k, b)) == points
    if not big5:
        assert row[0][1] == {(24, 4)}
    return row, k, bits, a, m, x[len(z):]


def exterior(k, x, y, a, b, tier, two):
    h = 32 if b else 24
    delta = y-price(k, b)
    assert delta >= (11 if b else 3)
    if delta+h <= tier:
        # A new declared group could occur here. It cannot coexist
        # with a high singleton on the old end page.
        assert not b and (a, k, delta, x-y) == (22, 3, 3, -25)
        assert delta+h+8 > tier and x+h < y
    if a == 29:
        # A two-byte word advances the residue by one and costs 16.
        assert not b and k == 5 and delta == 27
        assert 3*y-32*k+16 > score(k+1, b)+3*tier
        assert delta+8 > tier and delta+16+13 > tier
    else:
        assert a in SINGLE
    # Short cases and one representative per periodic residue.
    # At u=1 all larger t with the same residue have equal or
    # lower score ceilings after accounting for the short cases.
    for u in (0, 1):
        candidates = range(k+1, max(k, 3)+4) if u else [k]
        for t in candidates:
            if (t == 2) != two and b:
                continue
            residue = (0, 16, 8)[(t-k)%3]
            limit = 3*(least(t, b)-1)-32*t
            assert limit <= score(t, b)+3*tier
            for high in (0, 1):
                if x+h*(u+high) < y:
                    continue
                if 3*y-32*k+24*high+residue > limit:
                    continue
                if b:
                    assert delta+20+8 > tier
                    extra = residue
                else:
                    # In the unmarked case there is room for at most
                    # one Latin-1 singleton, then a UTF-8 or ASCII word.
                    assert not u or delta+12+16+8*high > tier
                    extra = min(residue, 14)
                lower = 3*x-32*k+3*h*u+(3*h+24)*high+extra
                assert lower > limit, (t, k, x, y, a, u, high, extra, lower, limit)


def inspect(line, b, cap, tier, two):
    row, k, y, a, m, tail = parse(line, b)
    assert k <= 2 or not two
    delta = y-price(k, b)
    assert 0 <= delta <= tier
    x = segments(row, b)
    if 3*x-32*(k+len(tail)) > cap:
        return 'core'
    assert row[-1][1] == {(26, 4)} and m == 4
    if tail:
        if a == 13:
            assert tail == b'\x98'
            if delta+24 > tier:
                return 'single page'
            assert not b and delta == 3 and k in (1, 2)
            f = 3*y-32*k+72
            assert f+39 > cap and f+32 > score(k+2, b)+3*tier
            assert delta+24+8 > tier
            return '98'
        assert a == 20 and tail == b'\xbd' and k == 2
        assert delta+24 > tier
        assert 3*y-32*k+24+16 > score(k+1, b)+3*tier
        assert 3*y-32*k+24+39 > cap
        return 'BD'
    exterior(k, x, y, a, b, tier, two)
    return 'aligned'


def verify(lines, b, cap, tier, two):
    start, flip = [i for i, row in enumerate(lines) if row.startswith('result ')]
    assert start == 0 and lines[0].startswith(f'result 0 {cap} ')
    assert lines[flip].startswith(f'result 1 {cap} ')
    assert lines[flip-1].startswith('calls ') and lines[-1].startswith('calls ')
    counts = Counter(inspect(line, b, cap, tier, two) for line in lines[1:flip-1])
    for line in lines[flip+1:-1]:
        fields = line.split()
        assert fields[0] == 'path' and fields[2:4] == ['1', '26.4=bd/bdbdef']
        assert int(fields[1].split('+')[1]) >= 57 and tier-19 < 24
    reverse = len(lines)-flip-2
    print('Band', b, 'through', tier, 'two only', two, 'cap', cap)
    print(lines[0], lines[flip-1])
    print(lines[flip], lines[-1])
    print('Forward', sum(counts.values()), sorted(counts.items()), 'reverse', reverse, flush=True)
    if not b:
        assert counts == {'core': 3426, 'aligned': 158, 'single page': 482, '98': 32, 'BD': 1}
        assert reverse == 29
    elif not two:
        assert counts == {'core': 245, 'aligned': 8, 'single page': 16} and reverse == 0
    else:
        assert counts == {'core': 470-2*b, 'aligned': 36, 'single page': 42, 'BD': 1}
        assert reverse == 2-b


CASES = [(0, 629, 33, False), (1, 677, 23, False), (2, 677, 21, False),
         (1, 701, 31, True), (2, 701, 29, True)]


def contacts(b, cap):
    return Path('out/strict-limits')/f'contacts-{b}-{cap}.txt'


def save(lines, *case):
    verify(lines, *case)
    path = contacts(*case[:2])
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text('\n'.join(lines)+'\n')
    print('SHA-256', sha256(path.read_bytes()).hexdigest(), path, flush=True)


def compare_growth(old, new):
    def counts(rows):
        return sum(sum(map(int, row.split()[3:5])) for row in rows if row.startswith('result '))
    for left, right in zip(old, new, strict=True):
        if left.startswith('result '):
            a, b = left.split(), right.split()
            assert a[:3]+a[5:] == b[:3]+b[5:]
        else:
            assert left == right
    before, after = counts(old), counts(new)
    assert before > after
    print('Growth bound, identical paths', sum(r.startswith('path ') for r in new),
          'states', before, 'to', after, 'reduction', f'{100*(1-after/before):.2f}%')


def search(saved=False, compare=False):
    catalog()
    implicit(dict(alphabet()), 701)
    if saved:
        for case in CASES:
            path = contacts(*case[:2])
            verify(path.read_text().splitlines(), *case)
            print('SHA-256', sha256(path.read_bytes()).hexdigest(), path, flush=True)
        return
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rules = folder/'rules'
        tables(rules)
        for two in (False, True):
            baseline = compile_search(folder, True, True, two) if two and compare else None
            if baseline:
                baseline = baseline.rename(folder/'two')
            engine = compile_search(folder, True, True, two, two)
            for b, cap, tier, flag in CASES:
                if flag != two:
                    continue
                with rules.open() as f:
                    result = run([engine, str(b), str(cap), '--tier', str(tier)], stdin=f,
                                 capture_output=True, text=True, check=True)
                assert result.stderr.splitlines() == PREFIX
                lines = result.stdout.splitlines()
                if baseline:
                    with rules.open() as f:
                        old = run([baseline, str(b), str(cap), '--tier', str(tier)], stdin=f,
                                  capture_output=True, text=True, check=True)
                    assert old.stderr.splitlines() == PREFIX
                    compare_growth(old.stdout.splitlines(), lines)
                save(lines, b, cap, tier, two)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--compare', action='store_true', help='Also repeat without the growth bound.')
    mode.add_argument('--saved', action='store_true',
                        help='Check saved contacts only. Does not redo inverse enumeration.')
    args = parser.parse_args()
    search(args.saved, args.compare)
