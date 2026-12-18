"""Compare complete path lists with and without the prefix filter."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from larger import tables

PREFIX = ['early 0 108709 10926', 'early 1 100051 2177']


def compile_search(folder, fast=False, both=False, two=False, grow=False):
    exe = folder/('fast' if fast else 'baseline')
    flags = ['-DQR_PERIOD_EARLY'] if fast else []
    if grow:
        assert two
        flags.append('-DQR_PERIOD_GROW')
    if two:
        flags.append('-DQR_PERIOD_TWO')
    if both:
        flags.append('-DQR_PERIOD_BOTH')
    run(['g++', '-std=c++20', '-D_GLIBCXX_ASSERTIONS', '-O3', *flags,
         'period.cpp', '-o', exe], check=True)
    return exe


def compare(regular, fast, prefix):
    assert prefix == PREFIX
    extra = sum(int(x) for line in prefix for x in line.split()[2:])
    counts = []
    for before, after in zip(regular, fast, strict=True):
        if before.startswith('result '):
            a, b = before.split(), after.split()
            assert a[:3]+a[5:] == b[:3]+b[5:]
            counts.append([sum(map(int, row[3:5])) for row in (a, b)])
        else:
            assert before == after
    assert len(counts) == 2
    old, new = map(sum, zip(*counts, strict=True))
    assert new+extra < old
    print('Identical paths', sum(row.startswith('path ') for row in fast),
          'baseline', old, 'filtered', new, 'prefix', extra,
          'total reduction', f'{100*(1-(new+extra)/old):.2f}%', flush=True)


def verify():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rules = folder/'rules'
        tables(rules)
        engines = [compile_search(folder, fast) for fast in (False, True)]
        for b, cap, tier in ((0, 575, ['15']), (1, 653, ['15']), (2, 659, ['15']),
                             (0, 576, ['18', '0'])):
            print('Band', b, 'ceiling', cap, flush=True)
            logs = []
            for exe in engines:
                with rules.open() as f:
                    result = run([exe, str(b), str(cap), '--tier', *tier], stdin=f,
                                 capture_output=True, text=True, check=True)
                logs.append(result.stdout.splitlines())
            compare(*logs, result.stderr.splitlines())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
