"""A mode-dependent cut for implicit Hanzi. See IMPLICIT_PRICES.md."""
from itertools import product
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from implicit_global import NARROW, transitions, utf8
from mappings import CODECS, HANZI, alphabet, masks, units
from optimize import capacity

FLOOR = 800
SCALE = 8
# Signed byte weights. These were chosen for traversal speed only.
WEIGHT = tuple(w - 56 for w in bytes.fromhex(
    '0000000000000000000000000000000000000000000000000000000000000000'
    '0000000000000000000000000000000000000000000000000000000000000000'
    'a7544f6171624e6651545f96815da187555e626e8a628d786e6074676365485d'
    '6299645b6864685b4273698785579679737c5d635d5d685b5d4f6570635d6d00'
    '9d819b612d7b9ca0816577717f795f738174707b786b847c865e858a5b737364'
    '527e70796c7c538ba5977c7c79616574625a86767c8082787f74966e6d66806d'
    '595da0ab76826b608f6277685e6d61626f7260746a6d6a5e5a60646d576a6b5b'
    '6c737b5b717d65725f7e6d6a665b6e72616267656780718e775d627867b06162'
))


def potential(reverse, mode, hit):
    if mode == 13:
        return 0
    if reverse == hit:
        return 512
    return -144 if mode == 8 else -384


def check_split():
    def switch(a, b):
        return 0 if a == b else 512 if b == 13 else 384

    for m, n, i, j in product((4, 8, 13), (4, 8, 13), (False, True), (False, True)):
        # i and j are hit flags on the left and right sides of a seam.
        if i or j:
            assert potential(False, m, i) - potential(True, n, j) <= switch(m, n)
        # In a single step only a Hanzi can create a new hit.
        if (i, j) != (True, False) and (i == j or n == 13):
            assert potential(False, m, i) - potential(False, n, j) <= switch(m, n)
            assert potential(True, n, j) - potential(True, m, i) <= switch(n, m)
        assert potential(False, m, True) <= 0 and potential(True, m, False) <= 0


def prove(exe, records, codec, left, power, *, floor=FLOOR, slope=0):
    # For a multiple-of-four slope, 4Y-G-slope*t is still a multiple of four.
    assert floor % 4 == slope % 4 == 0 and 0 <= slope < 24
    starts = {(x, y, mode) for x, y, mode, *_ in records
              if len(y) > len(x) and y.startswith(x)}
    assert len(starts) == 3 and all(mode == 13 for _, _, mode in starts)
    rows = []
    # Keep the same edge order as the earlier search. Recompute all costs.
    for x, y, mode, bad, _, mask in sorted(records, key=lambda t: (t[4], t)):
        assert 1 <= len(x) <= 3 and 1 <= len(y) <= 3 and mask
        assert not bad or mode == 13
        cost = SCALE * ((24-slope)*(len(y)-1) if mode == 4 else 12)
        if codec == 3:
            cost += sum(WEIGHT[b] for b in x) - sum(WEIGHT[b] for b in y)
        assert cost >= 0 and (codec == 20 or x == y or cost)
        rows.append(f'{x.hex()} {y.hex()} {mode} {int(bad)} {cost} {mask}\n')
    # The first Hanzi header already accounts for 64.
    right = (floor - 4 - NARROW.first) * SCALE - 1 - left
    args = [str(exe), str(left), str(right), str(power), str(len(rows))]
    result = check_output(args, text=True, input=''.join(rows))
    assert result.endswith('No join\n')
    print(result, end='', flush=True)


def verify():
    check_split()
    old = dict(alphabet())
    labels = masks(old)
    assert all(units(c)[29] == y for c, y in HANZI.items())
    assert all(units(c).get(e) == c.encode() for c in old if c.isascii() for e in CODECS)
    assert NARROW.scale == 4 and NARROW.join == 24 and NARROW.first == 64
    assert len(WEIGHT) == 256 and FLOOR % 4 == 0
    utf = transitions(old, labels, 26, NARROW)
    counts = tuple(utf8(utf, rev) for rev in (1, -1))
    assert counts == (14, 17)
    print('UTF-8 positive residuals', *counts, flush=True)
    Path('.tmp').mkdir(exist_ok=True)
    with TemporaryDirectory(dir='.tmp', prefix='implicit-split-') as tmp:
        exe = Path(tmp) / 'implicit_cut'
        source = Path(__file__).parent / 'v10_lower.cpp'
        run(['g++', '-DQR_IMPLICIT_SPLIT', '-std=c++20', '-O3', '-Wall', '-Wextra', str(source), '-o', str(exe)],
            check=True)
        for codec, name, power in ((20, 'Shift JIS', 23), (3, 'Latin-1', 27)):
            print(name, flush=True)
            records = transitions(old, labels, codec, NARROW)
            prove(exe, records, codec, 335*SCALE-1, power)
    print(f'Incompatible implicit plans require 4Y-G >= {FLOOR}')
    for level in 'LMQH':
        first_x = capacity(9, level) + 1
        greedy = 8*((first_x+7)//8)
        bound = (greedy + FLOOR + 3) // 4
        print(f'{level} requires at least {bound} expanded bits in this branch')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    verify()
