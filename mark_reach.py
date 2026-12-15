"""Zero-d reachability on arbitrary 29 and shared Hanzi cells. See MARK_REACH.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from larger import TMP, tables


def catalogue(path):
    starts, rules, marked = set(), set(), set()
    with path.open() as f:
        for row in f:
            raw, dest, page, mode, mask, dot = row.split()
            if page not in ('29', '30'):
                continue
            x, y = bytes.fromhex(raw), bytes.fromhex(dest)
            assert len(y) == 2 and min(y) >= 128 and 1 <= len(x) <= 3
            h = (0xa1 <= x[0] <= 0xa4 or 0xb0 <= x[0] <= 0xfa) and int(mask) & (1 << 29)
            k = int(mask) & (1 << 20)
            d = len(x)-1-int(len(x) == 2 and bool(h or k))
            if d or min(x) < 128:
                continue
            if int(dot):
                marked.add((x, y))
                continue
            if len(x) == 1 and y.startswith(x):
                starts.add(y[1])
            rules.add((x[0], x[1] if len(x) == 2 else -1, *y))
    assert starts == {0xa6, 0xae, 0xb1} and marked == {(b'\xb7', b'\xa1\xa4')}
    return ''.join('%d %d %d %d\n' % row for row in sorted(rules))


def verify():
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as work:
        path, exe = Path(work)/'words', Path(work)/'mark'
        tables(path)
        data = catalogue(path)
        run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', 'mark_reach.cpp',
             '-o', exe], check=True)
        output = check_output([exe], input=data, text=True)
    layers = [tuple(map(int, line.split())) for line in output.splitlines()]
    assert [i for i, _, _ in layers] == list(range(2, 35))
    assert layers[-1] == (34, 0, 3008275)
    print(output, end='')
    print('No high B7 singleton through 34 cells, with arbitrary 29/30 switches')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
