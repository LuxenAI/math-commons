"""Independent text-only encoder comparison for the periodic cores."""
import json
from subprocess import run

from compare_java import grids
from emit import READ_JS
from optimize import certify
from period_fit import second
from period_q14 import example as exact_q
from period_35 import witness as at35
from period_nineteen import example as nineteen
from period_tier import prices, witness
from projection import floor


def verify():
    cases = [(26, 'H', 454, 41, [None, (41, 51, True)]),
             (2, 'Q', 198, 29, [(25, 10, False), (25, 19, True)])]
    cases = [(second(t), t, level, cost, grid, control) for t, level, cost, grid, control in cases]
    for page in (15, 22):
        cases.append((witness(2, max(prices(2)), page), 2, 'H', 206, 29,
                      [(29, 13 if page == 15 else 14, False), (29, 21, True)]))
        cases.append((witness(8, max(prices(8)), page), 8, 'Q', 270, 29,
                      [None, (29, 29, True)]))
    for extra in (0, 1):
        for t, level, cost, grid, controls in (
                (8, 'H', 281, 33+4*extra, [None, (33, 31+2*extra, True)]),
                (5, 'Q', 249, 29, [(29, 26+2*extra, True), (29, 27+2*extra, True)])):
            s, z = nineteen(t, 0)
            pair = (s+'В'*extra, z+b'\xc2'*extra)
            cases.append((pair, t, level, cost+8*extra, grid, controls))
    for t, level, d, cost, grid, sizes in (
            (1, 'M', 32, 214, 25, [12,25]),
            (6, 'H', 32, 270, 33, [None,31]),
            (16, 'Q', 35, 377, 33, [None,44]),
            (25, 'Q', 35, 473, 37, [None,56])):
        controls = [(grid,n,True) if n else None for n in sizes]
        cases.append((at35(t,0,d),t,level,cost,grid,controls))
    cases.extend(new_cases())
    compare(cases)


def new_cases():
    return [(exact_q(t), t, 'Q', bits, 33, [None, (33,n,True)])
            for t, bits, n in ((13,353,43),(14,369,46))]


def compare(cases):
    for (text, raw), t, level, cost, grid, controls in cases:
        v, plan, _ = certify(text, raw, level)
        assert plan.bits == floor(text, raw, 0) == cost and grid == 17+4*v
        print('t', t, level, text, 'verified', cost, 'bits, width', grid, 'bytes', len(raw), raw.hex())
        for expected, (name, n, _, matrix, result) in zip(controls, grids(text, level), strict=True):
            if expected is None:
                assert name == 'ZXing' and n is matrix is result is None
                print(name, 'WriterException, no symbol')
                continue
            assert result.valid and result.ec_level == level and result.bytes != raw
            js = run(['node', str(READ_JS)], input=json.dumps(matrix).encode(),
                     capture_output=True, timeout=20)
            rejected = name == 'ZXing' and t == 5 and level == 'Q'
            if rejected:
                assert js.returncode == 1 and b'FormatException' in js.stderr
            else:
                js.check_returncode()
                assert json.loads(js.stdout) == [text, level]
            actual = n, len(result.bytes), result.text == text
            assert actual == expected
            js_status = 'JS FormatException' if rejected else 'JS text matches'
            print(name, 'width', n, js_status+', C++ matches', actual[2],
                  'other bytes', actual[1], result.bytes.hex())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
