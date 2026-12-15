"""The least 10-L price with fixed ending on 6, 30, 22. See SUFFIX701.md."""
from collections import defaultdict
from functools import cache
from pathlib import Path

from cuts import ALPHANUMERIC, proofs, words
from emit import stream
from mappings import HANZI, SHARED, units
from optimize import band_of, capacity, certify, solve

ENDING = (
    (6, 4, 'ĀĀ÷ˇĀĄũˇĄĄ§ˇ', 'c0c0f7b7c0a1fdb7a1a1a7b7'),
    (30, 13, '‘¨·‘', 'a1aea1a7a1a4a1ae'),
    (22, 4, 'ЎА¤ЎЎ±¤Ў§¤ЎГЎУЎг°°ААРЏ', 'a1c0a4a1a1b1a4a1a7a4a1c3a1d3a1e3b0b0c0c0d08f'),
)
TEXT = ''.join(t for _, _, t, _ in ENDING)
RAW = b''.join(bytes.fromhex(s) for _, _, _, s in ENDING)
OUT = Path('out/suffix701')
TARGETS = (
    ('啊”北±±”馈±馈ˇ览”ˇ览§ˇ览∫ˇ', (1860, 2196, 2224), (675, 695, 699), 11),
    ('啊”±±”馈±馈ˇ览”ˇ览§ˇ览∫ˇ览÷ˇ', (1864, 2190, 2218), (701, 721, 725), 10),
)


def check_data():
    assert len(TEXT) == 38 and len(RAW) == 42
    for p, mode, t, s in ENDING:
        encoded = b''.join(SHARED[c] if mode == 13 else units(c)[p] for c in t)
        assert encoded == bytes.fromhex(s)
    assert not (set(HANZI) | set(TEXT)) & set(ALPHANUMERIC + '\ufeff')
    assert 104 + 8*34 + 13*4 == 428
    assert (capacity(9, 'L'), capacity(10, 'L')) == (1856, 2192)


def endings(guess):
    """Reverse factorization against the known suffix with unknown preceding bytes."""
    layer = [(b'', ())]
    for c in reversed(TEXT):
        nxt = []
        for tail, path in layer:
            for x, labels in words(c, False, guess).items():
                data = x + tail
                if not (RAW.endswith(data) or data.endswith(RAW)):
                    continue
                if any(b < 0xa1 for b in data[:-len(RAW)]):
                    continue
                nxt.append((data, ((x, labels),) + path))
        layer = nxt
    return layer


def label(x, labels):
    pages = sum(1 << p for p, mode in labels if p and mode == 4)
    hanzi = (29, 13) in labels
    kanji = (20, 8) in labels
    assert pages and not (hanzi and kanji)
    assert not hanzi or pages == 1 << 29
    assert not kanji or pages == 1 << 20
    d = len(x) - 1 - hanzi - kanji
    assert d >= 0
    return pages, 5*d - 4*kanji, hanzi


def tail_price(steps, mask):
    joins = penalty = 0
    old_h = False
    for pages, cost, h in steps:
        overlap = pages & mask
        joins += bool(overlap)
        penalty += cost + 2*(old_h and h)
        mask, old_h = overlap or pages, h
    return joins, penalty


def suffixes():
    assert not endings(3) and not endings(26)
    groups = {}
    for data, path in endings(0):
        assert data.endswith(RAW)
        q = data[:-len(RAW)]
        assert 4 <= len(q) <= 6 and q not in groups
        steps = [label(x, a) for x, a in path]
        assert not steps[0][2] and tail_price(steps, 0)[0] >= 3
        groups[q] = steps
    assert len(groups) == 80
    print('80 distinct strict queues, minimum three joins in the ending')
    return groups


def moves():
    full = defaultdict(list)
    partial = defaultdict(list)
    positive = set()
    negative = set()
    for c, y in HANZI.items():
        assert len(y) == 2 and min(y) >= 0xa1
        for x, a in words(c, False, 0).items():
            mask, cost, h = label(x, a)
            assert 1 <= len(x) <= 3
            full[x].append((y, mask, cost, h))
            if x == y:
                assert (mask, cost, h) == (1 << 29, 0, True)
            if len(x) > 2 and x.startswith(y):
                negative.add(x[len(y):])
            if len(x) == 1 and y.startswith(x):
                positive.add((y[1:], mask, cost, h))
            for n in range(1, len(x)):
                if y.startswith(x[n:]):
                    partial[x[:n]].append((y[len(x)-n:], mask, cost, h))
    assert negative == {b'\x82'}
    assert positive == {(b'\xae', 1 << 9, 0, False), (b'\xa6', 1 << 21, 0, False),
                        (b'\xb1', 1 << 15, 0, False)}

    def extend(q):
        if not q:
            yield from positive
            yield b'', 1 << 29, 0, True
            return
        for n in range(1, min(3, len(q)) + 1):
            for y, mask, cost, h in full.get(q[:n], ()):
                yield q[n:] + y, mask, cost, h
        yield from partial.get(q, ())

    return extend


def exclusion():
    groups = suffixes()
    extend = moves()

    @cache
    def finish(q, mask):
        return tail_price(groups[q], mask)

    limit = (700 - 428)//13
    max_joins = (1248 + 40*limit - 1857)//24 - 3
    assert (limit, max_joins) == (20, 4)
    layer = {(b'', 0, 0, False): 0}
    summary = []
    for g in range(1, limit+1):
        nxt = {}
        for (q, mask, joins, old_h), value in layer.items():
            for r, pages, charge, h in extend(q):
                overlap = pages & mask
                j = joins + bool(overlap)
                if j > max_joins or len(r) > 6 + limit - g:
                    continue
                key = r, overlap or pages, j, h
                price = value + charge + 2*(old_h and h)
                if price < nxt.get(key, 10**9):
                    nxt[key] = price
        layer = nxt
        viable = []
        for (q, mask, joins, _), value in layer.items():
            if q not in groups:
                continue
            more, penalty = finish(q, mask)
            runs = g + 38 - joins - more
            body = 8*(42 + 2*g)
            if body + 24*runs >= 1857:
                viable.append(body + 32*runs - 5*(g+4) + value + penalty)
        if viable:
            summary.append((g, len(viable), min(viable)))
    assert summary == [(19, 1, 2196), (20, 2, 2209)]
    print('Hanzi cells, surviving states, strict middle floor', summary)


def verify():
    check_data()
    exclusion()
    for prefix, strict, expanded, base in TARGETS:
        text = prefix + TEXT
        lead = b''.join(HANZI[c] for c in prefix)
        raw = lead + RAW
        runs = ((29, 13, lead),) + tuple((p, m, bytes.fromhex(s)) for p, m, _, s in ENDING)
        assert len(stream(1, runs)) == 428 + 13*len(prefix) == expanded[0]
        for use, values, version in ((False, strict, base), (True, expanded, 5)):
            assert tuple(solve(text, raw, j, use).bits for j in range(3)) == values
            assert tuple(row['bits'] for row in proofs(text, raw, use)) == values
            v, plan, image = certify(text, raw, 'L', use)
            assert v == version and plan.bits == values[band_of(v)]
            assert all(values[band_of(i)] > capacity(i, 'L') for i in range(1, v))
            assert not use or runs == plan.segments
            label = 'expanded' if use else 'strict'
            folder = OUT / str(expanded[0])
            folder.mkdir(exist_ok=True, parents=True)
            (folder/(label+'.png')).write_bytes(image)
            (folder/(label+'.txt')).write_text(text+'\n'+raw.hex()+'\n'+''.join(
                f'{p} {m} {s.hex()}\n' for p, m, s in plan.segments))
            print(len(text), 'scalars', len(raw), 'bytes', label, values, v, 'L both readers')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
