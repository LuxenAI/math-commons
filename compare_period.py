"""Independent text-only encoder comparison for the double-dot cores."""
import json
from subprocess import run

from compare_java import grids
from emit import READ_JS
from optimize import certify
from period_fit import second
from projection import floor


def verify():
    cases = [(26, 'H', 454, 41, [None, (41, 51, True)]),
             (2, 'Q', 198, 29, [(25, 10, False), (25, 19, True)])]
    for t, level, cost, grid, controls in cases:
        text, raw = second(t)
        v, plan, _ = certify(text, raw, level)
        assert plan.bits == floor(text, raw, 0) == cost and grid == 17+4*v
        print('t', t, level, 'verified', cost, 'bits, width', grid, 'bytes', len(raw), raw.hex())
        for expected, (name, n, _, matrix, result) in zip(controls, grids(text, level), strict=True):
            if expected is None:
                assert name == 'ZXing' and n is matrix is result is None
                print(name, 'WriterException, no symbol')
                continue
            assert result.valid and result.ec_level == level and result.bytes != raw
            js = run(['node', str(READ_JS)], input=json.dumps(matrix).encode(),
                     capture_output=True, timeout=20, check=True)
            assert json.loads(js.stdout) == [text, level]
            actual = n, len(result.bytes), result.text == text
            assert actual == expected
            print(name, 'width', n, 'JS text matches, C++ matches', actual[2],
                  'other bytes', actual[1], result.bytes.hex())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
