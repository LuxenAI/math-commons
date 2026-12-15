"""Isolated Hanzi prices at middle and wide count widths. See CUT_WIDTHS.md."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from cut_price import example, literal_base
from cuts import factors
from emit import render, stream
from isolated16 import endpoints
from larger import tables
from optimize import solve
from projection import floor


def scan(binary, table, band):
    with table.open() as inp:
        rows = run([binary, str(band)], stdin=inp, check=True, text=True,
                   capture_output=True).stdout.splitlines()
    results = {}
    inverse = {}
    for line in rows:
        print(band, line, flush=True)
        name, *fields = line.split()
        if name == 'inverse':
            direction, states, queues = map(int, fields)
            assert 0 < queues <= states
            assert inverse.setdefault(direction, (states, queues)) == (states, queues)
            continue
        reverse, last, single, visits, states, cost = map(int, fields)
        key = reverse, last, single
        assert name == 'result' and 0 <= visits <= states and key not in results
        results[key] = cost
    assert set(inverse) == {0, 1}
    limit = 270+2*band
    assert results == {(0, 0, 0): limit, (0, 1, 0): limit-24,
                       (1, 0, 0): limit+1, (1, 1, 0): limit+1, (0, 1, 1): limit+1}


def witness(first, band, count, out):
    text, raw, _, _, _ = example(first)
    if count == 7:
        text = '\u3000'+text if first else text+'\u3000'
        raw = b'\xa1\xa1'+raw if first else raw+b'\xa1\xa1'
    version = (0, 10, 27)[band]
    header = 16+2*band
    interval = 246+2*band+24*first
    bits = interval+header+13*count+16
    [(guess, chain)] = factors(text, raw, False)
    assert not guess
    strict = solve(text, raw, band, False)
    assert strict.bits == literal_base(chain, band)
    # Pick an attaining plan explicitly. With six cells in band 1,
    # the optimizer is also allowed to return the all-Byte tie.
    plan = list(solve(text, raw, 0).segments)
    assert solve(text, raw, band).bits == floor(text, raw, band) == bits
    assert len(stream(version, plan)) == bits
    pos = 0 if first else -1
    parts = plan.copy()
    assert parts.pop(pos) == (29, 13, b'\xa1\xa1'*count)
    a, mode, pair = parts[pos]
    assert (a, mode) == (29, 4)
    assert pair == bytes.fromhex('a7a7a1ae' if first else 'baa5a7a7')
    parts[pos] = 29, 4, pair[2:] if first else pair[:2]
    assert len(stream(version, parts)) == interval
    joined = parts.copy()
    pad = b'\xa1\xa1'*count
    joined[pos] = 29, 4, pad+pair if first else pair+pad
    assert len(stream(version, joined)) == bits+3*count-header
    for label, segments in [('base', strict.segments), ('cut', plan), ('merged', joined)]:
        png = render(text, raw, 'Q', version, segments)
        (out/f'v{version}-{bits}-{label}.png').write_bytes(png)
    print('Version', version, 'Q', count, 'cells, base', strict.bits, 'cut', bits,
          'merged', bits+3*count-header, 'both readers passed', flush=True)


def controls():
    out = Path('out/cut-widths')
    out.mkdir(exist_ok=True, parents=True)
    for band, count in ((1, 6), (1, 7), (2, 7)):
        for first in (False, True):
            witness(first, band, count, out)


def verify():
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        path = folder/'rules'
        tables(path)
        endpoints(path)
        binary = folder/'price'
        run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
             'cut_price.cpp', '-o', binary], check=True)
        for band in (1, 2):
            scan(binary, path, band)
    controls()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
