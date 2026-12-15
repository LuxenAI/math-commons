"""Attained narrow-width savings for expanded budgets 273..352.

These synthetic witnesses establish attainable savings. Proving global
maximality requires a separate argument. Each point is checked with both
readers at M, independent cuts for both prices, and the broader fixed-input
projection for the expanded price.

The search followed frontier_l's residual state, retaining a high number
of greedy base openings and recording the text leading to each state.
The resulting witnesses need only two single-byte runs after the UTF-8
starter and shared Hanzi run. Below, generate them directly for replay.
"""
from cuts import proofs
from optimize import certify
from projection import floor


BASE = {273: 608, 278: 616, 281: 640,
        **{p: 4 * p - 472 for p in range(286, 351, 8)}}


def _spellings():
    """Yield Y, Hanzi text, middle ECI, middle text, final CP1251 text."""
    end = 'ЮАоАюАўА’Р’ВВ»'
    yield 273, '·', 15, '”ĪĄ', end + '№'
    yield 278, '·”', 15, 'Ī”ĪĄ', 'ЮАоАюАўР’ВВ»№'
    yield 281, '·', 15, '”Ī”ĪĄ', end
    for i in range(4):
        head = 'Ī”ĪĄ' + 'Ī' * (i // 2)
        tail = 'А' * (i // 2) + end + '№' * (i % 2)
        yield 286 + 8 * i, '·”', 15, head, tail

    # Change the first singleton page to ISO-8859-3. The repeated
    # section signs separate changes of alphabet in the base spelling.
    end = 'Х§е§х§ѕ§О§Ю§о§ю§ў'
    yield 318, '·”', 5, 'Ċ§', end + 'БСџ'
    for i, tail in enumerate(('БСџ', 'БСџ№', 'БССџ№', 'ББССџ№')):
        yield 326 + 8 * i, '·”', 5, 'ĊĦ', '±' + end + tail


def _points():
    for p, hanzi, page, first, last in _spellings():
        text = 'ط' + hanzi + first + last
        raw = ('ط'.encode() + hanzi.encode('euc_kr') +
               first.encode({15: 'iso8859_13', 5: 'iso8859_3'}[page]) +
               last.encode('cp1251'))
        assert p == 40 + 28 + 13 * len(hanzi) + 48 + 8 * (len(first) + len(last))
        yield p, text, raw.hex()


POINTS = tuple(_points())
ROWS = tuple((p, BASE[p], text, h) for p, text, h in POINTS)


def verify():
    assert tuple(p for p, *_ in POINTS) == tuple(BASE)
    for p, x, text, h in ROWS:
        raw = bytes.fromhex(h)
        assert floor(text, raw, 0) == p
        for expanded in (False, True):
            version, plan, _ = certify(text, raw, 'M', expanded)
            assert plan.bits == next(proofs(text, raw, expanded))['bits'] == (p if expanded else x)
            if expanded:
                assert version == 3
                modes = [(e, m) for e, m, _ in plan.segments]
                assert modes == [(26, 4), (30, 13), (15 if p < 318 else 5, 4), (22, 4)]
            else:
                assert version == (5 if x <= 688 else 6 if x <= 864 else 7)
        print('3-M', x, '->', p, 'bits, saving', x - p, '4Y-X', 4 * p - x, flush=True)
    # Each new listed witness strictly improves both attained quantities.
    for (p, x), (q, z) in zip(BASE.items(), list(BASE.items())[1:]):
        assert p < q and x < z and x - p < z - q


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
