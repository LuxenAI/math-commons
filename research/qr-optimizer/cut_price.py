"""Two sharp bit bounds for isolated Hanzi cuts. See CUT_PRICE.md."""
from itertools import product
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from cuts import factors, proofs
from emit import stream
from isolated16 import endpoints
from larger import tables
from mappings import CODECS
from optimize import certify, solve
from projection import floor


def check(table, folder):
    binary = folder/'cut-price'
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         'cut_price.cpp', '-o', binary], check=True)
    with table.open() as inp:
        lines = run([binary], stdin=inp, text=True, capture_output=True,
                    check=True).stdout.splitlines()
    results = {}
    reverse = []
    for line in lines:
        print(line, flush=True)
        name, *fields = line.split()
        if name == 'inverse':
            reverse.append(tuple(map(int, fields)))
            continue
        rev, last, single, visits, states, value = map(int, fields)
        assert name == 'result' and 0 <= visits <= states
        key = rev, last, single
        assert key not in results
        results[key] = value
    assert reverse == [(0, 105164, 74823), (1, 20041, 15167), (0, 105164, 74823)]
    # 239 means no solution through 238.
    assert results == {(0, 0, 0): 238, (0, 1, 0): 214,
                       (1, 0, 0): 239, (1, 1, 0): 239, (0, 1, 1): 239}


def literal_base(chain, band=0):
    # Both fixed inputs force a declaration on the very first word.
    # Price every labeling of their unique strict factorization.
    assert all(e for e, _ in chain[0][1])
    choices = [[(a, m, 8*len(x) if m == 4 else 13) for a, m in labels if a]
               for x, labels in chain]
    def cost(row):
        total = page = mode = 0
        for a, m, body in row:
            if a != page:
                total += 12
            if (a, m) != (page, mode):
                total += {4: (12, 20, 20), 8: (12, 14, 16), 13: (16, 18, 20)}[m][band]
            total += body
            page, mode = a, m
        return total
    return min(cost(row) for row in product(*choices))


def example(first):
    spaces = '\u3000'*6
    if first:
        text = spaces+'Ё‘źĽĄˇ·”¤§¤Гø'
        raw = bytes.fromhex('a1a1'*6+'a7a7a1aebca5a1b7a1a4a1b1a4a7a4c3b8')
        lower, price, t = 446, 348, 2
    else:
        text = 'ط·”Ċ§Хд亥Ё'+spaces
        raw = bytes.fromhex('d8b7a1a4a1b1c5a7d5e4baa5a7a7'+'a1a1'*6)
        lower, price, t = 398, 324, 3
    return text, raw, lower, price, t


def witness(first, out):
    text, raw, lower, price, t = example(first)
    [(guess, base)] = factors(text, raw, False)
    assert not guess and literal_base(base) == lower
    assert next(proofs(text, raw, False))['bits'] == (434 if first else 398)
    plan = solve(text, raw, 0)
    assert floor(text, raw, 0) == plan.bits == price
    assert len(stream(1, plan.segments)) == price
    words = []
    extra = 0
    for e, mode, data in plan.segments:
        codec = 'euc_kr' if e == 30 else CODECS[e]
        w = [c.encode(codec) for c in data.decode(codec)]
        if mode == 4:
            extra += len(data)-len(w)
        words.extend(w)
    assert extra == t
    lag = 0
    for i, ((x, _), y) in enumerate(zip(base, words, strict=True), 1):
        lag += len(y)-len(x)
        interior = 7 < i < len(text) if first else i < len(text)-7
        assert lag > 0 if interior else lag == 0
    parts = list(plan.segments)
    assert parts.pop(0 if first else -1) == (29, 13, b'\xa1\xa1'*6)
    pos = 0 if first else -1
    e, mode, word = parts[pos]
    assert (e, mode, len(word)) == (29, 4, 4)
    assert (word[:2] if first else word[2:]) == b'\xa7\xa7'
    parts[pos] = e, mode, word[2:] if first else word[:2]
    assert len(stream(1, parts)) == price-110
    print('Text', ascii(text), 'raw', raw.hex(), 'extra', t, 'bits', lower, price)
    for level, old, new in [('L', 4 if first else 3, 3), ('M', 4, 3),
                            ('Q', 5, 4), ('H', 6, 5)]:
        for flag, version, bits in [(False, old, lower), (True, new, price)]:
            v, p, png = certify(text, raw, level, flag)
            assert (v, p.bits) == (version, bits)
            name = 'expanded' if flag else 'base'
            (out/f'{price}-{level}-{name}.png').write_bytes(png)
        print(level, old, 'to', new, 'both readers passed', flush=True)


def verify():
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        path = folder/'rules'
        tables(path)
        endpoints(path)
        check(path, folder)
    out = Path('out/cut-price')
    out.mkdir(exist_ok=True, parents=True)
    for first in (False, True):
        witness(first, out)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
