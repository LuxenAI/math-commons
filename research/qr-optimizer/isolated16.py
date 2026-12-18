"""Sharp local losses from cropping an isolated Hanzi header. See ISOLATED16.md."""
from pathlib import Path
from tempfile import TemporaryDirectory

from cuts import factors
from expanded_prices import cases
from larger import tables
from mappings import HANZI, CODECS
from optimize import certify, solve
from projection import floor


def endpoints(table):
    found = set()
    for line in table.read_text().splitlines():
        u, v, page, mode, *_ = line.split()
        if page == '30':
            assert mode == '13'
        if (page, mode) != ('29', '4'):
            continue
        x, y = bytes.fromhex(u), bytes.fromhex(v)
        assert len(y) == 2 and 1 <= len(x) <= 3
        if len(x) == len(y):
            continue
        a, b = sorted((x, y), key=len)
        if b.startswith(a) or b.endswith(a):
            assert HANZI.get(y.decode(CODECS[29])) == y
            found.add((u, v))
    assert found == {('a1', v) for v in ('a1a6', 'a1ae', 'a1b1')} | {
        ('e7bc82', 'e7bc'), ('e4baa5', 'baa5')}
    print('Strict cut words', sorted(found))


def control(k, folder):
    text = '\u3000'*k+'Ё‘Ўˇ·”¤§¤Гø'
    raw = bytes.fromhex('a1a1'*k+'a7a7a1aea1b7a1a4a1b1a4a7a4c3b8')
    [(guess, chain)] = factors(text, raw, False)
    assert guess == 0
    old = [x for x, _ in chain]
    plan = solve(text, raw, 0)
    cost = 356 if k == 6 else 342
    assert plan.bits == floor(text, raw, 0) == cost
    first = ((29, 13, b'\xa1\xa1'*6), (29, 4, bytes.fromhex('a7a7a1ae')))
    if k == 6:
        assert plan.segments[:2] == first
    else:
        assert plan.segments[0] == (29, 4, raw[:2*k+4])
    words = []
    extra = 0
    for e, mode, data in plan.segments:
        codec = 'euc_kr' if e == 30 else CODECS[e]
        w = [c.encode(codec) for c in data.decode(codec)]
        words.extend(w)
        if mode == 4:
            extra += len(data)-len(w)
    assert extra == (2 if k == 6 else 7)
    lag = 0
    for i, (x, y) in enumerate(zip(old, words, strict=True), 1):
        lag += len(y)-len(x)
        if i <= k+1 or i == len(text):
            assert lag == 0
        else:
            assert lag > 0
    assert words[k] == old[k] == b'\xa7\xa7' and 'Ё' not in HANZI
    print('Leading cells', k, 'extra Byte bytes', extra, 'text', ascii(text), 'raw', raw.hex())
    for level, v, w in [('M', 4, 3+(k == 6)), ('Q', 5, 4), ('H', 6, 5)]:
        for flag, expected, bits in ((False, v, cost+74), (True, w, cost)):
            size, p, png = certify(text, raw, level, flag)
            assert (size, p.bits) == (expected, bits)
            name = 'expanded' if flag else 'base'
            (folder/f'{k}-{level}-{name}.png').write_bytes(png)
        print(level, 'versions', v, w, 'bits', cost+74, cost, 'both readers passed', flush=True)


def verify():
    with TemporaryDirectory() as temp:
        path = Path(temp)/'table'
        tables(path)
        endpoints(path)
    for l, y, count in [('M', 546, 148), ('Q', 446, 167), ('L', 657, 119)]:
        _, rows = cases(l, y, tight=True)
        matches = [r for r in rows if r[-1] == 3 and not r[-2]]
        assert len(matches) == count
        if l == 'M':
            assert rows[248] == (104, 17, 1, 24, 0, 1, 6, 3, 0, 3)
        print(l, y, 'isolated no-ASCII rows', count, flush=True)
    out = Path('out/isolated16')
    out.mkdir(exist_ok=True, parents=True)
    for k in (5, 6):
        control(k, out)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
