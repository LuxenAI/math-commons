"""Sharp isolated Kanji price with single-byte Byte words. See KANJI_SINGLE.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import factors
from emit import render, stream
from kanji_cut import boundary, segments
from kanji_widths import inverse
from larger import tables
from mappings import HANZI, SHARED
from optimize import band_of, capacity, certify, solve
from projection import floor


def example(short, k):
    if short:
        text = '‘źĽĄˇ·ĄĪĄЯҐпЅ｡'
        labels = [(29, 13, 'a1ae'), (4, 4, 'bca5a1b7'), (30, 13, 'a1a4'),
                  (6, 4, 'a1cf'), (21, 4, 'a5'), (22, 4, 'dfa5efbd'), (20, 4, 'a1')]
        words = 'a1ae bc a5 a1 b7 a1a4 a1 cf a5 df a5 ef bd a1'
    else:
        text = '”±ĄĄˇ”·§ЎЄЇЁŠ¯īŊ｡'
        labels = [(29, 13, 'a1b1a1c0'), (4, 4, 'a1a1b7'), (30, 13, 'a1b1a1a4'),
                  (22, 4, 'a7a1aaafa8'), (6, 4, 'a9afefbd'), (20, 4, 'a1')]
        words = 'a1b1 a1c0 a1 a1 b7 a1b1 a1a4 a7 a1 aa af a8 a9 af ef bd a1'
    parts = [(a, m, bytes.fromhex(w)) for a, m, w in labels+[(20, 8, '8abf'*k)]]
    return text+'漢'*k, b''.join(row[2] for row in parts), parts, words.split()+['8abf']*k


def prices(short, k, b):
    strict = (344, 410, 412) if short else (504, 610, 612)
    separate = (310, 356, 362) if short else (320, 358, 364)
    return strict[b]+13*k, separate[b]+13*k


def paths(short, k, b):
    t, raw, plan, words = example(short, k)
    x, y = prices(short, k, b)
    v = (1, 10, 27)[b]
    assert len(stream(v, plan)) == y
    assert len(stream(v, plan[:-1])) == y-13*k-12-2*b
    assert b''.join(bytes.fromhex(w) for w in words) == raw
    assert len(t) == len(words)
    i = 0
    for a, mode, w in plan:
        n = len(w) if mode == 4 else len(w)//2
        assert all(len(words[j]) == (2 if mode == 4 else 4) for j in range(i, i+n))
        i += n
    assert i == len(t)
    for expanded in (False, True):
        covers = list(factors(t, raw, expanded))
        assert len(covers) == 1+expanded and all(not g for g, _ in covers)
        if not expanded:
            lag = 0
            for i, ((old, _), w) in enumerate(zip(covers[0][1], words, strict=True), 1):
                lag += len(bytes.fromhex(w))-len(old)
                assert lag > 0 if i < len(t)-k else lag == 0
        want = y-int(short and b == 0) if expanded else x
        assert min(segments(c, b) for _, c in covers) == solve(t, raw, b, expanded).bits == want
        if expanded:
            assert floor(t, raw, b) == want
    return t, raw, plan, x, y


def controls(dest):
    for k in (4, 5):
        t, raw, plan, x, y = paths(False, k, 0)
        for level in 'LMQH':
            v, base, original = certify(t, raw, level, False)
            w, opt, reduced = certify(t, raw, level)
            assert base.bits == x and opt.bits == y and w < v < 10
            if level == 'Q':
                assert (v, w) == (6, k)
            (dest/f'{k}-{level}-base.png').write_bytes(original)
            (dest/f'{k}-{level}-expanded.png').write_bytes(render(t, raw, level, w, plan))
            if k == 4:
                (dest/f'{k}-{level}-tie.png').write_bytes(reduced)
            print('Two initial cells', k, level, 'base', v, x, 'expanded', w, y,
                  'both readers passed', flush=True)
    t, raw, plan, x, y = paths(True, 5, 0)
    assert (x, y) == (409, 375)
    better = solve(t, raw, 0)
    assert better.bits == y-1 and better.segments[0] == (29, 4, b'\xa1\xae')
    for tag, seg in [('hanzi', plan), ('byte', better.segments)]:
        (dest/f'one-cell-{tag}.png').write_bytes(render(t, raw, 'Q', 4, seg))
    print('Single initial cell at 4-Q', y, 'to', better.bits, 'both readers passed')
    for b, v, k in [(1, 10, 5), (2, 27, 6)]:
        for short in (False, True):
            t, raw, plan, x, y = paths(short, k, b)
            for name, parts in [('base', solve(t, raw, b, False).segments), ('expanded', plan)]:
                png = render(t, raw, 'Q', v, parts)
                (dest/f'v{v}-first{2-short}-{name}.png').write_bytes(png)
            print('Fixed Q', v, 'initial cells', 2-short, 'k', k, 'bits', x, y,
                  'both readers passed', flush=True)
    for v, k in [(10, 67), (27, 469)]:
        t, raw, plan, _ = example(True, k)
        for e, tag in [(False, 'base'), (True, 'expanded')]:
            w, opt, png = certify(t, raw, 'Q', e)
            assert w == v+(not e) and opt.bits == prices(True, k, band_of(w))[int(e)]
            if e:
                assert list(opt.segments) == plan
            (dest/f'{k}-Q-{tag}.png').write_bytes(png)
            print('Cells', k, 'Q', tag, w, opt.bits, 'both readers passed', flush=True)
    for b, (v, k) in enumerate([(9, 118), (26, 815), (40, 1791)]):
        t, raw, plan, _ = example(b != 0, k)
        y = prices(b != 0, k, b)[1]
        assert y <= capacity(v, 'L') < y+13
        assert solve(t, raw, b).bits == y
        (dest/f'{k}-L-expanded.png').write_bytes(render(t, raw, 'L', v, plan))
        print('Upper endpoint', v, 'L', k, y, 'both readers passed', flush=True)


def search():
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        table, exe = d/'rules', d/'check'
        tables(table)
        boundary(table)
        inverse(table)
        starts = set()
        for row in table.read_text().splitlines():
            x, y, page, mode, *_ = row.split()
            if mode == '4':
                continue
            if len(y) > len(x):
                assert not y.endswith(x)
                if y.startswith(x):
                    starts.add((x, y, int(page), int(mode)))
        assert starts == {('a1', 'a1'+t, a, 13) for t in ['a6', 'ae', 'b1']
                          for a in [29, 30] if t != 'a6' or a == 29}
        assert {HANZI[c].hex() for c in '‘”'} == {SHARED[c].hex() for c in '‘”'} == {'a1ae', 'a1b1'}
        print('Five starts', sorted(starts), flush=True)
        run(['g++', '-O3', '-Wall', '-Wextra', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
             'cut_price.cpp', '-o', exe], check=True)
        for b, p in enumerate([308, 342, 346]):
            with table.open() as inp:
                lines = check_output([exe, f'single-{b}'], stdin=inp, text=True).splitlines()
            assert len(lines) == 4 and lines[0].startswith('inverse 0 ')
            for line in lines:
                print(b, line, flush=True)
            assert lines[-2:] == ['inverse 1 0 0', f'result 1 1 0 0 0 {p+1}']
            label, *nums = lines[1].split()
            assert label == 'result' and nums[:3] == ['0', '1', '0']
            assert 0 < int(nums[3]) <= int(nums[4]) and int(nums[5]) == p


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder = Path('out/kanji-single')
    folder.mkdir(exist_ok=True, parents=True)
    controls(folder)
    search()
