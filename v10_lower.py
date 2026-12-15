"""Implicit incompatible Hanzi cannot shrink base v10 to v4 at L or M.

Run python3 -B v10_lower.py. The proof uses the reversible grammar,
narrow count widths and a required base spelling. See V10_LOWER.md.
"""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from implicit_global import NARROW, transitions, utf8
from mappings import CODECS, HANZI, alphabet, masks, units
from optimize import capacity

FLOOR = 720


def prove(executable, records, left, power):
    # The very first non-ASCII scalar of any positive excursion opens H.
    starts = {(x, y, mode) for x, y, mode, *_ in records
              if len(y) > len(x) and y.startswith(x)}
    assert len(starts) == 3 and all(mode == 13 for _, _, mode in starts)
    # Costs are checked by implicit_global.transitions. The compiled search
    # adds mode openings and saved greedy starts, in units of 4Y-X.
    rows = []
    for x, y, mode, bad, cost, mask in sorted(records, key=lambda t: (t[4], t)):
        assert 1 <= len(x) <= 3 and 1 <= len(y) <= 3 and cost >= 0 and mask
        rows.append(f'{x.hex()} {y.hex()} {mode} {int(bad)} {cost} {mask}\n')
    right = FLOOR - 2 - NARROW.first - left
    args = [str(executable), str(left), str(right), str(power), str(len(rows))]
    result = check_output(args, text=True, input=''.join(rows))
    assert result.endswith('No join\n')
    print(result, end='', flush=True)


def verify():
    old = dict(alphabet())
    labels = masks(old)
    assert all(units(c)[29] == y for c, y in HANZI.items())
    assert all(units(c).get(e) == c.encode() for c in old if c.isascii() for e in CODECS)
    assert NARROW.scale == 4 and NARROW.join == 24 and NARROW.first == 64
    utf = transitions(old, labels, 26, NARROW)
    counts = tuple(utf8(utf, rev) for rev in (1, -1))
    assert counts == (14, 17)
    print('UTF-8 positive residuals', *counts, flush=True)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / 'implicit_cut'
        source = Path(__file__).with_suffix('.cpp')
        run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', str(source), '-o', str(exe)],
            check=True)
        for codec, name, left, power in ((20, 'Shift JIS', 318, 20), (3, 'Latin-1', 306, 26)):
            print(name, flush=True)
            records = transitions(old, labels, codec, NARROW)
            prove(exe, records, left, power)
    print(f'Incompatible implicit plans require 4Y-G >= {FLOOR}')
    for level in 'LMQH':
        first_x = capacity(9, level) + 1
        greedy = 8*((first_x+7)//8)
        bound = (greedy + FLOOR + 3) // 4
        assert bound == dict(L=646,M=546,Q=446,H=382)[level]
        assert bound > capacity(4, level)
        print(f'{level} requires at least {bound} expanded bits in this branch')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    verify()
