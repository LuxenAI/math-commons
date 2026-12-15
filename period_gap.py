"""The eight-bit gap between input-optimal incompatibilities. See PERIOD_GAP.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import factors
from emit import render, stream
from kanji_cut import segments
from larger import tables
from mappings import alphabet
from optimize import capacity, certify, solve
from period import example, implicit, price, strict
from projection import floor

OUT = Path('out/period-gap')


def check_search(band, lines):
    cap = (551, 629, 635)[band]
    for i, line in enumerate([lines[0], lines[-1]]):
        tag, rev, top, before, after, *minimum = line.split()
        assert (tag, int(rev), int(top)) == ('result', i, cap)
        actual = list(map(int, minimum))
        target = [3*price(t, band)-32*t for t in (3, 1, 2)]
        assert all(u >= v for u, v in zip(actual, target, strict=True))
        if i:
            assert actual == [cap+1]*3
        print('Band', band, line)
    assert lines[-2] == ('calls 1801' if not band else 'calls 936')
    check_paths(band, lines[1:-2], lines[-2])


def check_paths(band, paths, calls):
    crossing = []
    aligned = []
    for line in paths:
        tag, score, start, *rules, end = line.split()
        assert (tag, start) == ('path', '0')
        if end == '1':
            # The last assignment has only one-byte words. A stricter
            # side already ahead cannot realign without a new opening.
            assert score in ('1+9', '2+9') and rules[-1] == '13.4=e0b898/b8'
            crossing.append(line)
        else:
            assert end == '0'
            aligned.append(line)
    assert len(crossing) == (32 if not band else 0)
    expected = [
        'path '+str(i)+'+0 0 26.4=d8/d8b7 '+opening+
        '30.13=a1/a1b1 22.4=a4/a4 22.4=a1b1/a7 22.4=a4/a4 22.4=a7a4/c3 15.4=c3b8/b8 0'
        for i, opening in enumerate(('30.13=b7/a1a4 ', '26.4=b7/c2b7 30.13=c2b7/a1a4 '), 1)]
    if not band:
        expected.append('path 0+9 0 26.4=d8/d8b7 30.13=b7/a1a4 29.4=a1/a7a7 '
                        '29.4=a4a7/a4a7 7.4=a7a4/b3 22.4=a7b3/d1 22.4=d19f/9f 0')
    assert sorted(aligned) == sorted(expected)
    print('Rejected crossings', len(crossing), 'aligned', len(aligned), calls)
    print(*aligned, sep='\n', flush=True)


def search():
    implicit(dict(alphabet()), 635)
    with TemporaryDirectory() as tmp:
        exe, rules = Path(tmp)/'period', Path(tmp)/'rules'
        tables(rules)
        run(['g++', '-O3', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
             'period.cpp', '-o', exe], check=True)
        for b, cap in enumerate((551, 629, 635)):
            with rules.open() as f:
                lines = check_output([exe, str(b), str(cap), '--gap'], stdin=f, text=True)
            check_search(b, lines.splitlines())


def exceptional(q):
    prefix = '😀'*q
    text = prefix+'ط·ЁぇГСџ'
    raw = bytes.fromhex('d8b7a1a4a7a7a4a7b3d19f')
    parts = [(26, 4, prefix.encode()+raw[:2]), (30, 13, raw[2:4]), (29, 4, raw[4:8]),
             (7, 4, raw[8:9]), (22, 4, raw[9:])]
    return text, prefix.encode()+raw, parts


def limits():
    affected = []
    for b, v in enumerate((9, 26, 40)):
        scores = [3*price(t, b)-32*t for t in (3, 1, 2)]
        for j in range(3):
            for i in range(3):
                assert scores[i]+(0, 16, 8)[(j-i)%3]-scores[j] in (0, 24)
        for level in 'LMQH':
            cap = capacity(v, level)
            t = next(i for i in range(1, cap) if price(i, b) > cap)-1
            if strict(t, b) > cap and price(t, b)+8 > cap:
                affected.append((v, level))
                print('Both fit upper bound', v, level, t-1, 'excluded', t,
                      'minimum', price(t, b), 'strict at equality', strict(t, b),
                      'next price', price(t, b)+8, 'cap', cap)
    assert affected == [(9, 'M'), *((26, k) for k in 'LMQH'), (40, 'M'), (40, 'Q')]


def verify():
    limits()
    OUT.mkdir(exist_ok=True, parents=True)
    for t in range(1, 10):
        text, raw = example(t)
        text, raw = text+'a', raw+b'a'
        for b in range(3):
            values = list(factors(text, raw, True))
            assert len(values) == 2 and not any(g for g, _ in values)
            y = price(t, b)+8
            assert min(segments(row, b) for _, row in values) == y
            plan = solve(text, raw, b)
            assert plan.bits == y and plan.segments[1][0:2] == (30, 13)
        if t <= 3:
            for flag in (False, True):
                v, plan, data = certify(text, raw, 'M', flag)
                (OUT/f't{t}-{"expanded" if flag else "base"}.png').write_bytes(data)
                print('Second price sample', t, 'expanded', flag, 'M', v, plan.bits)
    text, raw, plan = exceptional(0)
    assert solve(text, raw, 0, False).bits == solve(text, raw, 0).bits == floor(text, raw, 0) == 184
    assert [h.hex() for _, _, h in solve(text, raw, 0, False).segments] == [
        'd8b7', 'a1', 'a4a7a7a4a7b3', 'd19f']
    assert len(stream(1, plan)) == 209
    (OUT/'core-209.png').write_bytes(render(text, raw, 'L', 2, plan))
    print('Exceptional core', text, raw.hex(), '209 bits, strict copy 184', flush=True)
    drops = 0
    for level in 'LMQH':
        for v in range(1, 10):
            q, r = divmod(capacity(v, level)-208, 32)
            if r or q < 1:
                continue
            text, raw, old = exceptional(q)
            y = 208+32*q
            assert len(stream(v, old)) == y+1 and price(3*q+3, 0)+3 == y+1
            png = render(text, raw, level, v+1, old)
            w, full, reduced = certify(text, raw, level)
            assert w == v and full.bits == y == solve(text, raw, 0, False).bits
            assert floor(text, raw, 0) == y
            (OUT/f'{v}-{level}-candidate.png').write_bytes(png)
            (OUT/f'{v}-{level}-minimum.png').write_bytes(reduced)
            print('Boundary', level, 'copies', q, 'candidate', v+1, len(stream(v+1, old)),
                  'minimum', v, y, 'both readers', flush=True)
            drops += 1
    assert drops == 11


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
    verify()
