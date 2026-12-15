"""Local text-only comparison on both isolated-cut witnesses, at Q."""
import json
from subprocess import run

from compare_java import grids
from cut_price import example
from emit import READ_JS
from optimize import certify


def verify():
    for first in (False, True):
        text, raw, _, price, _ = example(first)
        version, plan, _ = certify(text, raw, 'Q', True)
        assert version == 4 and plan.bits == price
        print(price, 'bits at Q, verified grid 33, bytes', len(raw), raw.hex())
        expected = [('ZXing', 34 if first else 30), ('Nayuki', 39 if first else 31)]
        for (engine, size), (name, n, _, matrix, z) in zip(expected, grids(text), strict=True):
            assert engine == name and n == (33 if first else 29)
            assert z and z.valid and z.ec_level == 'Q'
            assert len(z.bytes) == size and z.bytes != raw
            js = run(['node', str(READ_JS)], input=json.dumps(matrix).encode(),
                     capture_output=True, timeout=20)
            if name == 'Nayuki':
                assert z.text == text and js.returncode == 0
                assert json.loads(js.stdout) == [text, 'Q']
                status = 'both texts match'
            else:
                assert z.text != text and js.returncode != 0
                assert b'FormatException' in js.stderr
                status = 'C++ text differs, JS FormatException'
            print(engine, 'grid', n, status, 'bytes', size, 'differ', z.bytes.hex())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
