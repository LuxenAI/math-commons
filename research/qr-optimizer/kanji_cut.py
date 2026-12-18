"""Sharp cost of losing one Kanji opening. See KANJI_CUT.md."""
from collections import Counter
from pathlib import Path
from subprocess import run, check_output
from tempfile import TemporaryDirectory

from cuts import factors
from emit import stream, render
from larger import tables
from optimize import capacity, certify, solve
from projection import floor


def boundary(table):
    path = [('d8', 'd8b7', 26, 4), ('b7', 'a1a4', 30, 13),
            ('a1', 'a1', 22, 4), ('a4', 'aa', 22, 4), ('a1', 'a8', 22, 4),
            ('aa', 'a9', 6, 4), ('a8a9', 'ef', 6, 4), ('efbdbd', 'bd', 20, 4)]
    missing = set(path)
    endings = Counter()
    for row in table.read_text().splitlines():
        old, new, page, mode, *_ = row.split()
        missing.discard((old, new, int(page), int(mode)))
        if page != '20':
            continue
        for direction in (1, -1):
            x, y = bytes.fromhex(old)[::direction], bytes.fromhex(new)[::direction]
            assert len(y) <= 2 and len(x) <= 3
            # Neither Byte nor Kanji on 20 can repay a negative lead.
            assert len(x) >= len(y) or not y.endswith(x)
            if mode == '4':
                for i in range(1, len(x)-len(y)+1):
                    if x[i:].startswith(y):
                        endings[direction, x[:i].hex(), x[i+len(y):].hex()] += 1
    assert not missing
    words = []
    q = b''
    for i, (x, y, a, m) in enumerate(path, 1):
        x, y = bytes.fromhex(x), bytes.fromhex(y)
        if words and words[-1][:2] == (a, m):
            y0 = words.pop()[2]
        else:
            y0 = b''
        words.append((a, m, y0+y))
        if i == len(path):
            assert q == b'\xef' and x == q+y+b'\xbd'
        else:
            assert (q+y).startswith(x) and len(q+y) > len(x)
            q = (q+y)[len(x):]
    assert len(stream(1, words)) == 201
    print('201-bit partial path leaves one unmatched base byte BD')
    assert endings == {(1, 'efbd', ''): 31, (-1, 'af', ''): 1,
                       (1, 'ef', 'bd'): 1, (-1, 'bd', 'ef'): 1}
    print('Terminal leads and overshoots', sorted(endings.items()), flush=True)


def search():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        table, exe = folder/'rules', folder/'cut'
        tables(table)
        boundary(table)
        run(['g++', '-O3', '-Wall', '-Wextra', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
             'cut_price.cpp', '-o', exe], check=True)
        for cmd, price in [('kanji', 241), ('kanji-cross', 201)]:
            with table.open() as inp:
                lines = check_output([exe, cmd], stdin=inp, text=True).splitlines()
            assert len(lines) == 4
            for rev in range(2):
                a, b = lines[2*rev:2*rev+2]
                print(cmd, a, flush=True)
                print(cmd, b, flush=True)
                assert a.startswith(f'inverse {rev} ')
                label, direction, last, single, visits, reached, cost = b.split()
                assert (label, direction, last, single) == ('result', str(rev), '1', '0')
                assert 0 < int(visits) <= int(reached) and int(cost) == price+rev


def example(k):
    text = 'ط·ĄĪĄЯҐпЅ｡'+'漢'*k
    raw = bytes.fromhex('d8b7a1a4a1cfa5dfa5efbda1'+'8abf'*k)
    explicit = [(26, 4, 'd8b7'), (30, 13, 'a1a4'), (6, 4, 'a1cf'),
                (21, 4, 'a5'), (22, 4, 'dfa5efbd'), (20, 4, 'a1'), (20, 8, '8abf'*k)]
    return text, raw, [(a, m, bytes.fromhex(w)) for a, m, w in explicit]


def segments(chain, band=0):
    """Test whole segments, independently of the per-word optimizer."""
    headers = {4: (12, 20, 20), 8: (12, 14, 16), 13: (16, 18, 20)}
    assert all(a for a, _ in chain[0][1])
    costs = [{} for _ in range(len(chain)+1)]
    costs[0][0] = 0
    for i, (_, labels) in enumerate(chain):
        active = labels.copy()
        total = 0
        for j in range(i, len(chain)):
            word, choices = chain[j]
            active.intersection_update(choices)
            if not active:
                break
            total += len(word)
            for a, m in active:
                if not a:
                    continue
                body = 8*total if m == 4 else 13*(j-i+1)
                fee = min(cost+12*(p != a) for p, cost in costs[i].items())
                dest = costs[j+1]
                dest[a] = min(dest.get(a, 10**6), fee+headers[m][band]+body)
    return min(costs[-1].values())


def verify_family():
    dest = Path('out/kanji-cut')
    dest.mkdir(exist_ok=True, parents=True)
    hits = []
    for k in range(4, 124):
        text, raw, explicit = example(k)
        x, y = 264+13*k, 253+13*k
        assert len(stream(1, explicit[:-1])) == 241
        assert len(stream(1, explicit)) == y
        for flag, bits in ((False, x), (True, y)):
            paths = list(factors(text, raw, flag))
            assert len(paths) == 1+flag and all(not g for g, _ in paths)
            assert min(segments(row) for _, row in paths) == bits
            assert solve(text, raw, 0, flag).bits == bits
            if not flag:
                chain = paths[0][1]
                lag = 0
                words = 'd8b7 a1a4 a1 cf a5 df a5 ef bd a1'.split()+['8abf']*k
                for i, ((old, _), new) in enumerate(zip(chain, words, strict=True), 1):
                    lag += len(bytes.fromhex(new))-len(old)
                    assert lag > 0 if i < 10 else lag == 0
        if k in (4, 5, 7, 10):
            assert floor(text, raw, 0) == y
        for level in 'LMQH':
            v = next(i for i in range(1, 10) if y <= capacity(i, level)) \
                if y <= capacity(9, level) else None
            if v is None or (k != 4 and x <= capacity(v, level)):
                continue
            u, base, png = certify(text, raw, level, False)
            w, opt, reduced = certify(text, raw, level, True)
            assert w == v and opt.bits == y and base.bits == segments(chain, int(u >= 10))
            assert u == w+(x > capacity(w, level))
            (dest/f'{k}-{level}-base.png').write_bytes(png)
            (dest/f'{k}-{level}-expanded.png').write_bytes(reduced)
            if k == 4:
                tie = render(text, raw, level, w, explicit)
                (dest/f'{k}-{level}-separate.png').write_bytes(tie)
            else:
                assert list(opt.segments) == explicit
                hits.append((k, level, u, w))
            print('Cells', k, level, 'versions', u, w, 'bits', base.bits, y, 'both readers passed', flush=True)
    assert len(hits) == 21 and hits[-1] == (123, 'L', 10, 9)
    assert 253+13*124 > capacity(9, 'L')
    print('120 sharp lengths, 21 version drops, 54 renders')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify_family()
    search()
